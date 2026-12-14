import re
from pathlib import Path

from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

from database import SessionLocal
from models import Product

MANUALS_COUNT = 5
MANUALS_DIR = (
    Path(__file__).resolve().parent.parent.parent / "frontend" / "public" / "manuals"
)


def _slugify(name: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", name.strip().lower()).strip("-")
    return slug or "product"


def _build_manual_lines(product_name: str, description: str) -> list[tuple[str, bool]]:
    """Build ~150-word synthetic manual content with required headings."""
    desc = description.strip() or f"{product_name} designed for everyday desk and home use."
    return [
        ("Synthetic manual for learning", False),
        (f"{product_name} - Official Product Manual", True),
        (
            f"Overview: Thank you for choosing the {product_name}. {desc} "
            f"Please read this guide carefully before using your {product_name} for the first time.",
            False,
        ),
        ("How to Use", True),
        (
            f"1. Unbox your {product_name} and inspect it for any visible shipping damage. "
            f"2. Place or connect the {product_name} on a clean, dry, and stable surface away from direct heat or moisture. "
            f"3. Follow standard setup steps for your computer or workspace, and ensure all cables or connectors are seated firmly. "
            f"4. After use, store the {product_name} in a cool, dust-free area and clean it gently with a dry microfiber cloth.",
            False,
        ),
        ("Troubleshooting", True),
        (
            f"If the {product_name} does not respond or perform as expected, disconnect and reconnect it, "
            f"verify power or port connections, and test with another port or device. "
            f"Restarting your computer often resolves temporary recognition issues.",
            False,
        ),
        ("Warranty", True),
        (
            f"This {product_name} includes a 1-year limited warranty covering manufacturing defects under normal use. "
            f"Damage caused by spills, drops, or unauthorized modification is not covered. "
            f"Keep your order number from Simple Shop as proof of purchase for warranty support.",
            False,
        ),
    ]


def _draw_wrapped_text(c: canvas.Canvas, text: str, x: int, y: int, max_chars: int = 85, line_height: int = 15) -> int:
    words = text.split()
    line = ""
    for word in words:
        candidate = f"{line} {word}".strip()
        if len(candidate) <= max_chars:
            line = candidate
        else:
            c.drawString(x, y, line)
            y -= line_height
            line = word
    if line:
        c.drawString(x, y, line)
        y -= line_height
    return y


def write_manual_pdf(product: Product, output_dir: Path) -> Path:
    filename = f"{_slugify(product.name)}.pdf"
    pdf_path = output_dir / filename
    c = canvas.Canvas(str(pdf_path), pagesize=letter)
    width, height = letter
    y = height - 50
    x = 50

    for text, is_heading in _build_manual_lines(product.name, product.description):
        if is_heading:
            y -= 8
            c.setFont("Helvetica-Bold", 12)
        else:
            c.setFont("Helvetica", 10)
        y = _draw_wrapped_text(c, text, x, y)
        if y < 60:
            c.showPage()
            y = height - 50

    c.save()
    return pdf_path


def main() -> None:
    MANUALS_DIR.mkdir(parents=True, exist_ok=True)
    db = SessionLocal()
    try:
        products = db.query(Product).order_by(Product.id.asc()).limit(MANUALS_COUNT).all()
    finally:
        db.close()

    if not products:
        print("No products found in the database.")
        return

    for product in products:
        path = write_manual_pdf(product, MANUALS_DIR)
        print(f"Created {path.name}")


if __name__ == "__main__":
    main()
