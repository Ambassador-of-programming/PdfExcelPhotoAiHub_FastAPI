"""
Вспомогательные функции для генерации PDF в разных форматах
"""

import os
import shutil
import subprocess
import tempfile
from pathlib import Path


def create_pdf_txt_format(text: str, output_path: str, title: str = "Документ") -> bool:
    """
    Создает PDF в текстовом формате (generate_txt_pdf.py)
    Использует reportlab для красивого форматирования

    Args:
        text: Текст для PDF
        output_path: Путь к выходному файлу
        title: Заголовок документа

    Returns:
        True если успешно, False если ошибка
    """
    try:
        from reportlab.lib.colors import HexColor
        from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
        from reportlab.lib.units import cm
        from reportlab.pdfbase import pdfmetrics
        from reportlab.pdfbase.ttfonts import TTFont
        from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

        ttf_dir = Path(__file__).parent.parent.parent.parent / "ttf"

        # Регистрируем шрифты
        pdfmetrics.registerFont(TTFont("DejaVuSans", str(ttf_dir / "DejaVuSans.ttf")))
        pdfmetrics.registerFont(
            TTFont("DejaVuSans-Bold", str(ttf_dir / "DejaVuSans-Bold.ttf"))
        )
        pdfmetrics.registerFont(
            TTFont("DejaVuSans-Oblique", str(ttf_dir / "DejaVuSans-Oblique.ttf"))
        )
        pdfmetrics.registerFont(
            TTFont(
                "DejaVuSans-BoldOblique", str(ttf_dir / "DejaVuSans-BoldOblique.ttf")
            )
        )
        body_font = "DejaVuSans"
        heading_font = "DejaVuSans-Bold"

        # Создаем документ
        doc = SimpleDocTemplate(
            output_path,
            pagesize=A4,
            rightMargin=2.5 * cm,
            leftMargin=2.5 * cm,
            topMargin=2.5 * cm,
            bottomMargin=2.5 * cm,
        )

        # Создаем стили
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            "CustomTitle",
            parent=styles["Heading1"],
            fontSize=24,
            textColor=HexColor("#1f4788"),
            spaceAfter=30,
            alignment=TA_CENTER,
            fontName=heading_font,
        )

        body_style = ParagraphStyle(
            "CustomBody",
            parent=styles["BodyText"],
            fontSize=11,
            textColor=HexColor("#1a1a1a"),
            alignment=TA_JUSTIFY,
            fontName=body_font,
            spaceAfter=12,
            leading=16,
        )

        # Подготавливаем содержимое
        story = []
        story.append(Paragraph(title, title_style))
        story.append(Spacer(1, 0.5 * cm))

        # Разбиваем текст на параграфы и добавляем
        paragraphs = text.strip().split("\n\n")
        for para in paragraphs:
            if para.strip():
                # Заменяем переносы строк внутри параграфа на пробелы
                para_clean = para.replace("\n", " ").strip()
                story.append(Paragraph(para_clean, body_style))

        # Создаем PDF
        doc.build(story)
        return True
    except Exception as e:
        print(f"Ошибка создания PDF (txt формат): {e}")
        return False


def create_pdf_latex_format(
    text: str, output_path: str, title: str = "Документ"
) -> bool:
    """
    Создает PDF в LaTeX формате с поддержкой кириллицы через XeLaTeX

    Args:
        text: LaTeX текст для PDF
        output_path: Путь к выходному файлу
        title: Заголовок документа

    Returns:
        True если успешно, False если ошибка
    """
    print("=" * 80)
    print("DEBUG: Входной текст (ДО очистки)")
    print("=" * 80)
    print(f"Длина: {len(text)} символов")
    print("Первые 300 символов:")
    print(text[:300])
    print("=" * 80)

    # КРИТИЧЕСКИ ВАЖНО: Очищаем LaTeX код от AI
    # text = clean_ai_latex_output(text)

    print("DEBUG: После очистки")
    print("=" * 80)
    print("Первые 300 символов:")
    print(text[:300])
    print("=" * 80)

    # Оборачиваем LaTeX код в полный документ
    full_latex = rf"""{text}"""

    # ИСПРАВЛЕНО: Используем mkdtemp вместо TemporaryDirectory для полного контроля
    tmpdir = None
    try:
        tmpdir = tempfile.mkdtemp()
        tex_file = os.path.join(tmpdir, "document.tex")

        try:
            # Записываем LaTeX файл
            with open(tex_file, "w", encoding="utf-8") as f:
                f.write(full_latex)

            # Сохраняем debug копию
            debug_tex = output_path.replace(".pdf", "_debug.tex")
            with open(debug_tex, "w", encoding="utf-8") as f:
                f.write(full_latex)
            print(f"📝 Debug: {debug_tex}")

        except Exception as e:
            print(f"❌ Ошибка записи: {e}")
            return False

        try:
            print("🔄 Компиляция XeLaTeX...")

            env = os.environ.copy()
            env.update(
                {
                    "LC_ALL": "C.UTF-8",
                    "LANG": "C.UTF-8",
                    "MIKTEX_USERCONFIG": tmpdir,
                    "MIKTEX_USERDATA": tmpdir,
                    "MIKTEX_USERINSTALL": tmpdir,
                    "MIKTEX_AUTOINSTALL": "yes",
                }
            )

            subprocess.run(
                [
                    "xelatex",
                    "-interaction=batchmode",
                    "-halt-on-error",
                    "-file-line-error",
                    "document.tex",
                ],
                cwd=tmpdir,
                capture_output=True,
                text=True,
                timeout=190,
                env=env,
                stdin=subprocess.DEVNULL,
            )

            pdf_file = os.path.join(tmpdir, "document.pdf")

            if os.path.exists(pdf_file):
                shutil.copy(pdf_file, output_path)
                print(f"✅ PDF создан: {output_path}")
                return True
            else:
                print("❌ PDF не создан")

                # Сохраняем лог
                log_file = os.path.join(tmpdir, "document.log")
                if os.path.exists(log_file):
                    debug_log = output_path.replace(".pdf", "_debug.log")
                    with open(log_file, encoding="utf-8", errors="replace") as f:
                        log = f.read()
                    with open(debug_log, "w", encoding="utf-8", errors="replace") as f:
                        f.write(log)
                    print(f"📝 Log: {debug_log}")

                    # Показываем ошибки
                    for i, line in enumerate(log.split("\n")):
                        if line.startswith("! "):
                            print(f"🔴 {line}")

                return False

        except subprocess.TimeoutExpired:
            print("❌ Timeout - LaTeX завис")
            return False
        except Exception as e:
            print(f"❌ Ошибка: {e}")
            return False

    finally:
        # ИСПРАВЛЕНО: Гарантированно удаляем временную директорию со всеми файлами
        if tmpdir and os.path.exists(tmpdir):
            try:
                # ignore_errors=True игнорирует ошибки при удалении
                shutil.rmtree(tmpdir, ignore_errors=True)
                print(f"✅ Временная директория удалена: {tmpdir}")
            except Exception as e:
                print(f"⚠️ Ошибка при удалении временной директории: {e}")
                # Всё равно продолжаем работу


def generate_pdf_by_format(
    text: str, output_path: str, title: str, format_type: int = 1
) -> bool:
    """
    Генерирует PDF в выбранном формате

    Args:
        text: Текст для PDF
        output_path: Путь к выходному файлу
        title: Заголовок документа
        format_type: 1 - текстовый (reportlab), 2 - LaTeX (xelatex)

    Returns:
        True если успешно, False если ошибка
    """
    if format_type == 2:
        return create_pdf_latex_format(text, output_path, title)
    else:
        # По умолчанию используем текстовый формат
        return create_pdf_txt_format(text, output_path, title)
