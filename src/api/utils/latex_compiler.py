"""
Утилиты для компиляции LaTeX в PDF
"""

import os
import shutil
import subprocess
import tempfile
from pathlib import Path


class LaTeXCompiler:
    """Класс для компиляции LaTeX в PDF"""

    def __init__(self, output_dir: str = "output"):
        """
        Инициализация компилятора

        Args:
            output_dir: Директория для результатов
        """
        self.output_dir = Path(output_dir)
        self.tex_dir = self.output_dir / "tex"
        self.pdf_dir = self.output_dir / "pdf"
        self.log_dir = self.output_dir / "logs"

        # Создаём директории
        self.tex_dir.mkdir(parents=True, exist_ok=True)
        self.pdf_dir.mkdir(parents=True, exist_ok=True)
        self.log_dir.mkdir(parents=True, exist_ok=True)

    def save_latex(self, task_id: str, latex_content: str) -> Path:
        """
        Сохранить LaTeX контент в файл

        Args:
            task_id: ID задачи
            latex_content: Контент LaTeX

        Returns:
            Путь к созданному файлу
        """
        tex_file = self.tex_dir / f"{task_id}.tex"
        tex_file.write_text(latex_content, encoding="utf-8")
        print(f"✅ LaTeX сохранён: {tex_file}")
        return tex_file

    def compile_to_pdf(self, tex_file: Path) -> tuple[bool, Path | None, str]:
        """
        Скомпилировать LaTeX файл в PDF с помощью XeLaTeX

        Args:
            tex_file: Путь к .tex файлу

        Returns:
            Кортеж (успех: bool, путь_к_PDF: Optional[Path], сообщение: str)
        """
        if not tex_file.exists():
            return False, None, f"Файл не найден: {tex_file}"

        tmpdir = None
        try:
            tmpdir = tempfile.mkdtemp()

            # Копируем tex файл во временную директорию
            tmp_tex = Path(tmpdir) / tex_file.name
            shutil.copy(tex_file, tmp_tex)

            # Подготавливаем окружение
            env = os.environ.copy()
            env.update(
                {
                    "LC_ALL": "C.UTF-8",
                    "LANG": "C.UTF-8",
                    "MIKTEX_AUTOINSTALL": "yes",
                }
            )

            # Компилируем с помощью xelatex
            result = subprocess.run(
                [
                    "xelatex",
                    "-interaction=batchmode",
                    "-halt-on-error",
                    "-file-line-error",
                    str(tmp_tex),
                ],
                cwd=tmpdir,
                capture_output=True,
                text=True,
                timeout=120,
                env=env,
                stdin=subprocess.DEVNULL,
            )

            # Проверяем результат
            pdf_file = Path(tmpdir) / tmp_tex.stem / ".pdf"
            if pdf_file.exists():
                # Копируем PDF в финальную директорию
                output_pdf = self.pdf_dir / f"{tex_file.stem}.pdf"
                shutil.copy(pdf_file, output_pdf)
                print(f"✅ PDF создан: {output_pdf}")
                return True, output_pdf, "Успешная компиляция"
            else:
                # Ищем PDF в tmpdir (иногда он создаётся там)
                pdf_candidates = list(Path(tmpdir).glob("*.pdf"))
                if pdf_candidates:
                    output_pdf = self.pdf_dir / f"{tex_file.stem}.pdf"
                    shutil.copy(pdf_candidates[0], output_pdf)
                    print(f"✅ PDF создан: {output_pdf}")
                    return True, output_pdf, "Успешная компиляция"

                # Сохраняем лог для анализа
                log_file = Path(tmpdir) / tmp_tex.stem / ".log"
                if log_file.exists():
                    log_output = self.log_dir / f"{tex_file.stem}.log"
                    shutil.copy(log_file, log_output)
                    error_msg = self._parse_latex_errors(log_file)
                    return False, None, f"Ошибка компиляции: {error_msg}"

                return False, None, "PDF не был создан"

        except subprocess.TimeoutExpired:
            return False, None, "Timeout: LaTeX завис"
        except FileNotFoundError:
            return (
                False,
                None,
                "xelatex не найден в системе. Установите MiKTeX или TeX Live.",
            )
        except Exception as e:
            return False, None, f"Ошибка: {str(e)}"
        finally:
            # Очищаем временную директорию
            if tmpdir and Path(tmpdir).exists():
                try:
                    shutil.rmtree(tmpdir, ignore_errors=True)
                except:
                    pass

    def _parse_latex_errors(self, log_file: Path) -> str:
        """
        Парсить ошибки из LaTeX лога

        Args:
            log_file: Путь к .log файлу

        Returns:
            Первое сообщение об ошибке
        """
        try:
            with open(log_file, encoding="utf-8", errors="replace") as f:
                for line in f:
                    if line.startswith("!"):
                        return line.strip()
        except:
            pass
        return "Неизвестная ошибка"

    def compile_batch(self, task_latex_map: dict) -> dict:
        """
        Скомпилировать batch задач

        Args:
            task_latex_map: Словарь {task_id: latex_content}

        Returns:
            Словарь {task_id: (success: bool, pdf_path: str)}
        """
        results = {}

        for task_id, latex_content in task_latex_map.items():
            try:
                # Сохраняем LaTeX
                tex_file = self.save_latex(task_id, latex_content)

                # Компилируем в PDF
                success, pdf_path, message = self.compile_to_pdf(tex_file)

                results[task_id] = {
                    "success": success,
                    "pdf_path": str(pdf_path) if pdf_path else None,
                    "message": message,
                    "tex_path": str(tex_file),
                }

                if success:
                    print(f"✅ Задача {task_id}: успешно")
                else:
                    print(f"❌ Задача {task_id}: {message}")

            except Exception as e:
                results[task_id] = {
                    "success": False,
                    "pdf_path": None,
                    "message": str(e),
                    "tex_path": None,
                }
                print(f"❌ Задача {task_id}: {str(e)}")

        return results

    def create_latex_template(self, task_id: str, title: str, solution: str) -> str:
        """
        Создать полноценный LaTeX документ из решения

        Args:
            task_id: ID задачи
            title: Название задачи
            solution: Контент решения

        Returns:
            Полный LaTeX документ
        """
        latex = rf"""
\documentclass[a4paper,12pt]{{article}}
\usepackage[utf8]{{inputenc}}
\usepackage[russian]{{babel}}
\usepackage[T2A]{{fontenc}}
\usepackage{{amsmath}}
\usepackage{{amssymb}}
\usepackage{{geometry}}
\usepackage{{tikz}}

\geometry{{margin=2cm}}

\usetikzlibrary{{shapes,arrows}}

\title{{{title}}}
\author{{Auto-generated}}
\date{{\today}}

\begin{{document}}

\maketitle

\section*{{Решение}}

{solution}

\end{{document}}
"""
        return latex.strip()
