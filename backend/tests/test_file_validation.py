from app.core.file_validation import is_allowed_upload_extension, sanitize_filename


def test_sanitize_filename_blocks_traversal_and_checks_extensions():
    assert sanitize_filename("../../etc/passwd") == "passwd"
    assert sanitize_filename("..\\..\\evil\x00report.pdf") == "evilreport.pdf"
    assert is_allowed_upload_extension("brief.PDF") is True
    assert is_allowed_upload_extension("payload.pdf.exe") is False
