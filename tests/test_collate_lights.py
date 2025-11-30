"""
Unit tests for CollateLights.
"""

import tempfile
from pathlib import Path

import pytest

from collate_lights import extract_filter_name, get_files_to_copy, collate_lights


class TestExtractFilterName:
    """Tests for the extract_filter_name function."""
    
    def test_extract_filter_o(self):
        """Test extracting O (Oxygen) filter."""
        dirname = "Light_BIN-1_6248x4176_EXPOSURE-1200.00s_FILTER-O_mono_DATE-2025-11-10"
        assert extract_filter_name(dirname) == "O"
    
    def test_extract_filter_h(self):
        """Test extracting H (Hydrogen-alpha) filter."""
        dirname = "Light_BIN-1_6248x4176_EXPOSURE-1800.00s_FILTER-H_mono_DATE-2025-10-30"
        assert extract_filter_name(dirname) == "H"
    
    def test_extract_filter_s(self):
        """Test extracting S (Sulfur) filter."""
        dirname = "Light_BIN-1_6248x4176_EXPOSURE-1800.00s_FILTER-S_mono_DATE-2025-11-08"
        assert extract_filter_name(dirname) == "S"
    
    def test_extract_filter_b(self):
        """Test extracting B (Blue) filter."""
        dirname = "Light_BIN-1_6248x4176_EXPOSURE-600.00s_FILTER-B_mono_DATE-2025-10-24"
        assert extract_filter_name(dirname) == "B"
    
    def test_extract_filter_luminance(self):
        """Test extracting L (Luminance) filter."""
        dirname = "Light_BIN-1_6248x4176_EXPOSURE-300.00s_FILTER-L_mono_DATE-2025-10-20"
        assert extract_filter_name(dirname) == "L"
    
    def test_extract_filter_rgb(self):
        """Test extracting multi-character filter names."""
        dirname = "Light_BIN-1_6248x4176_EXPOSURE-300.00s_FILTER-RGB_mono_DATE-2025-10-20"
        assert extract_filter_name(dirname) == "RGB"
    
    def test_no_filter_in_name(self):
        """Test directory without FILTER in name returns None."""
        dirname = "Light_BIN-1_6248x4176_EXPOSURE-300.00s_mono_DATE-2025-10-20"
        assert extract_filter_name(dirname) is None
    
    def test_empty_string(self):
        """Test empty string returns None."""
        assert extract_filter_name("") is None
    
    def test_just_filter_pattern(self):
        """Test minimal FILTER pattern."""
        assert extract_filter_name("FILTER-X") == "X"


class TestGetFilesToCopy:
    """Tests for the get_files_to_copy function."""
    
    def test_finds_files_in_filter_directories(self):
        """Test that files are found in directories with filter names."""
        with tempfile.TemporaryDirectory() as tmpdir:
            source = Path(tmpdir)
            
            # Create directory structure
            filter_o_dir = source / "Light_FILTER-O_DATE-2025-11-10"
            filter_o_dir.mkdir()
            (filter_o_dir / "image1.xisf").write_text("test")
            (filter_o_dir / "image2.xisf").write_text("test")
            
            filter_h_dir = source / "Light_FILTER-H_DATE-2025-10-30"
            filter_h_dir.mkdir()
            (filter_h_dir / "image3.xisf").write_text("test")
            
            files = get_files_to_copy(source)
            
            assert len(files) == 3
            
            # Check filter names are extracted correctly
            filter_names = {f[1] for f in files}
            assert filter_names == {"O", "H"}
    
    def test_skips_directories_without_filter(self):
        """Test that directories without FILTER pattern are skipped."""
        with tempfile.TemporaryDirectory() as tmpdir:
            source = Path(tmpdir)
            
            # Create directory without FILTER
            no_filter_dir = source / "SomeOtherDirectory"
            no_filter_dir.mkdir()
            (no_filter_dir / "image.xisf").write_text("test")
            
            # Create directory with FILTER
            filter_dir = source / "Light_FILTER-O_DATE-2025-11-10"
            filter_dir.mkdir()
            (filter_dir / "image.xisf").write_text("test")
            
            files = get_files_to_copy(source)
            
            assert len(files) == 1
            assert files[0][1] == "O"
    
    def test_skips_files_in_root(self):
        """Test that files in the root source directory are skipped."""
        with tempfile.TemporaryDirectory() as tmpdir:
            source = Path(tmpdir)
            
            # Create file in root
            (source / "rootfile.txt").write_text("test")
            
            # Create directory with file
            filter_dir = source / "Light_FILTER-O_DATE-2025-11-10"
            filter_dir.mkdir()
            (filter_dir / "image.xisf").write_text("test")
            
            files = get_files_to_copy(source)
            
            assert len(files) == 1
    
    def test_empty_source_directory(self):
        """Test empty source directory returns empty list."""
        with tempfile.TemporaryDirectory() as tmpdir:
            source = Path(tmpdir)
            files = get_files_to_copy(source)
            assert files == []


class TestCollateLights:
    """Tests for the main collate_lights function."""
    
    def test_copies_files_to_filter_directories(self):
        """Test that files are copied to correct filter directories."""
        with tempfile.TemporaryDirectory() as tmpdir:
            base = Path(tmpdir)
            source = base / "source"
            dest = base / "dest"
            source.mkdir()
            
            # Create source structure
            filter_o_dir = source / "Light_FILTER-O_DATE-2025-11-10"
            filter_o_dir.mkdir()
            (filter_o_dir / "image1.xisf").write_text("oxygen1")
            (filter_o_dir / "image2.xisf").write_text("oxygen2")
            
            filter_h_dir = source / "Light_FILTER-H_DATE-2025-10-30"
            filter_h_dir.mkdir()
            (filter_h_dir / "image3.xisf").write_text("hydrogen")
            
            # Run collation
            counts = collate_lights(source, dest)
            
            # Verify counts
            assert counts == {"O": 2, "H": 1}
            
            # Verify directory structure
            assert (dest / "FILTER_O").is_dir()
            assert (dest / "FILTER_H").is_dir()
            
            # Verify files exist and content is correct
            assert (dest / "FILTER_O" / "image1.xisf").read_text() == "oxygen1"
            assert (dest / "FILTER_O" / "image2.xisf").read_text() == "oxygen2"
            assert (dest / "FILTER_H" / "image3.xisf").read_text() == "hydrogen"
    
    def test_dry_run_does_not_copy(self):
        """Test that dry run mode does not copy files."""
        with tempfile.TemporaryDirectory() as tmpdir:
            base = Path(tmpdir)
            source = base / "source"
            dest = base / "dest"
            source.mkdir()
            
            # Create source structure
            filter_o_dir = source / "Light_FILTER-O_DATE-2025-11-10"
            filter_o_dir.mkdir()
            (filter_o_dir / "image1.xisf").write_text("oxygen1")
            
            # Run collation in dry run mode
            counts = collate_lights(source, dest, dry_run=True)
            
            # Verify counts are still returned
            assert counts == {"O": 1}
            
            # Verify destination was not created
            assert not dest.exists()
    
    def test_creates_destination_directory(self):
        """Test that destination directory is created if it doesn't exist."""
        with tempfile.TemporaryDirectory() as tmpdir:
            base = Path(tmpdir)
            source = base / "source"
            dest = base / "nested" / "dest"
            source.mkdir()
            
            # Create source structure
            filter_o_dir = source / "Light_FILTER-O_DATE-2025-11-10"
            filter_o_dir.mkdir()
            (filter_o_dir / "image1.xisf").write_text("test")
            
            # Run collation
            collate_lights(source, dest)
            
            # Verify destination was created
            assert dest.is_dir()
            assert (dest / "FILTER_O").is_dir()
    
    def test_source_not_found_raises_error(self):
        """Test that FileNotFoundError is raised for missing source."""
        with tempfile.TemporaryDirectory() as tmpdir:
            source = Path(tmpdir) / "nonexistent"
            dest = Path(tmpdir) / "dest"
            
            with pytest.raises(FileNotFoundError):
                collate_lights(source, dest)
    
    def test_source_is_file_raises_error(self):
        """Test that NotADirectoryError is raised if source is a file."""
        with tempfile.TemporaryDirectory() as tmpdir:
            source = Path(tmpdir) / "file.txt"
            source.write_text("test")
            dest = Path(tmpdir) / "dest"
            
            with pytest.raises(NotADirectoryError):
                collate_lights(source, dest)
    
    def test_empty_source_returns_empty_dict(self):
        """Test that empty source directory returns empty dict."""
        with tempfile.TemporaryDirectory() as tmpdir:
            source = Path(tmpdir) / "source"
            dest = Path(tmpdir) / "dest"
            source.mkdir()
            
            counts = collate_lights(source, dest)
            
            assert counts == {}
    
    def test_multiple_directories_same_filter(self):
        """Test files from multiple directories with same filter are combined."""
        with tempfile.TemporaryDirectory() as tmpdir:
            base = Path(tmpdir)
            source = base / "source"
            dest = base / "dest"
            source.mkdir()
            
            # Create multiple O filter directories
            filter_o_dir1 = source / "Light_FILTER-O_DATE-2025-11-10"
            filter_o_dir1.mkdir()
            (filter_o_dir1 / "image1.xisf").write_text("test1")
            
            filter_o_dir2 = source / "Light_FILTER-O_DATE-2025-11-11"
            filter_o_dir2.mkdir()
            (filter_o_dir2 / "image2.xisf").write_text("test2")
            
            # Run collation
            counts = collate_lights(source, dest)
            
            # Verify all files are in same FILTER_O directory
            assert counts == {"O": 2}
            assert (dest / "FILTER_O" / "image1.xisf").exists()
            assert (dest / "FILTER_O" / "image2.xisf").exists()

