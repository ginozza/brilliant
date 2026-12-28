import os

import pytest

pytest.importorskip("pathspec")
pytest.importorskip("onnxruntime")
from brilliant import project_index as ix
from brilliant import semantic


@pytest.fixture
def pair(tmp_path, monkeypatch):
    if not all((semantic.ROOT / k).exists() for k in semantic.FILES):
        pytest.skip("Requires local E5 setup")
    monkeypatch.setattr(ix, "CACHE", tmp_path / "cache")
    roots = []
    for name in ("one", "two"):
        root = tmp_path / name / "same"
        root.mkdir(parents=True)
        (root / ".brilliant-root").touch()
        roots.append(root)
    return roots


def test_change_same_size_delete_move(pair):
    a, b = pair
    for root, marker in [(a, "ALPHA"), (b, "BETA")]:
        (root / "manual.md").write_text(
            "Recover password and restore access " + marker, encoding="utf8"
        )
        assert ix.refresh(root)["changed"] == 1
        assert ix.refresh(root)["changed"] == 0
    assert ix.folder(a) != ix.folder(b)
    q = "recover password"
    assert "ALPHA" in ix.search(a, q)[0]["excerpt"]
    assert "BETA" in ix.search(b, q)[0]["excerpt"]
    p = a / "manual.md"
    st = p.stat()
    p.write_bytes(p.read_bytes().replace(b"ALPHA", b"GAMMA"))
    os.utime(p, ns=(st.st_atime_ns, st.st_mtime_ns))
    assert not ix.search(a, q, sync=False)
    assert "GAMMA" in ix.search(a, q)[0]["excerpt"]
    p.rename(a / "notes.md")
    assert ix.search(a, q)[0]["path"] == "notes.md"
    (a / "notes.md").unlink()
    assert ix.search(a, q) == []
    assert ix.refresh(a)["chunks"] == 0
    assert "BETA" in ix.search(b, q)[0]["excerpt"]


def test_exclusions(pair):
    a, b = pair
    (a / ".gitignore").write_text("ignored/\n")
    (a / ".brilliantignore").write_text("draft.md")
    for directory in ["ignored", "node_modules", "private", "nested"]:
        (a / directory).mkdir()
        (a / directory / "a.py").write_text("print(42)")
    (a / "nested" / ".git").mkdir()
    assert ix.root_for(a / "nested") == a / "nested"
    for p in ["draft.md", ".env", "secrets.py", "token.pem"]:
        (a / p).write_text("hidden")
    (a / "bad.py").write_text("api_key='ABC123456789'")
    (a / "example.py").write_text("def restore_account(): return True")
    stats = ix.refresh(a)
    assert stats["files"] == {"excluded": 1, "ok": 1}
    assert stats["chunks"] == 1
    (a / ".brilliantignore").write_text("*.md\n*.py")
    assert ix.refresh(a)["removed"] == 2
    (a / ".brilliant-off").touch()
    assert ix.root_for(a) is None
    with pytest.raises(ValueError):
        ix.refresh(a)


def test_document_and_code(pair):
    root, _ = pair
    (root / "session.py").write_text(
        "def reset_password():\n    return 'reset user password'"
    )
    (root / "garden.md").write_text(
        "Planting tomato seeds in spring. Water and sunlight."
    )
    assert ix.search(root, "how to reset user password")[0]["path"] == "session.py"
    assert ix.search(root, "tomato garden sunlight")[0]["path"] == "garden.md"
    assert all("excerpt" not in r for r in ix.search(root, "tomato", excerpt=False))
    assert b"Planting tomato" not in (ix.folder(root) / "vectors.sqlite").read_bytes()


def test_pdf_and_docx(pair):
    from zipfile import ZipFile

    from pypdf import PdfWriter
    from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject

    root, _ = pair
    writer = PdfWriter()
    page = writer.add_blank_page(width=300, height=300)
    stream = DecodedStreamObject()
    stream.set_data(b"BT /F1 10 Tf 20 130 Td (Maritime ocean tides) Tj ET")
    page[NameObject("/Contents")] = writer._add_object(stream)
    font = DictionaryObject(
        {
            NameObject("/Type"): NameObject("/Font"),
            NameObject("/Subtype"): NameObject("/Type1"),
            NameObject("/BaseFont"): NameObject("/Helvetica"),
        }
    )
    page[NameObject("/Resources")] = DictionaryObject(
        {NameObject("/Font"): DictionaryObject({NameObject("/F1"): font})}
    )
    writer.write(root / "paper.pdf")
    with ZipFile(root / "guide.docx", "w") as z:
        z.writestr(
            "word/document.xml",
            '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body><w:p><w:r><w:t>Chocolate pudding recipe</w:t></w:r></w:p></w:body></w:document>',
        )
    assert ix.search(root, "maritime ocean tides")[0]["location"] == "p1"
    assert ix.search(root, "chocolate pudding recipe")[0]["path"] == "guide.docx"


def test_independent_locks(pair, tmp_path):
    from filelock import FileLock

    from brilliant.cli import invoke, parser

    home = tmp_path / "unused"
    with FileLock(str(home) + ".lock"):
        for root in pair:
            args = parser().parse_args(
                ["--home", str(home), "index", "sync", "--root", str(root)]
            )
            assert invoke(args)["chunks"] == 0
    assert not home.exists()
