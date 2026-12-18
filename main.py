import sys
import sqlite3

from PyQt6 import uic  # Импортируем uic — наш переводчик с XML на Python
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QAction
from PyQt6.QtWidgets import QApplication, QMainWindow, QTableWidgetItem, QMenuBar


class MyWidget(QMainWindow):
    def __init__(self):
        super().__init__()
        uic.loadUi('school.ui', self)  # Загружаем дизайн: одна строка — и всё работает!

        # В файле формы меню открывается вверх и уходит за край окна.
        self.menubar.setDefaultUp(False)
        self.load_classes()

    def show_users(self, class_id):
        con = sqlite3.connect("school.db")
        con.row_factory = sqlite3.Row  # Включаем «умные» строки

        cur = con.cursor()
        result = cur.execute(
            "SELECT * FROM users WHERE class_id = ?",
            (class_id,),
        ).fetchall()

        # Устанавливаем количество строк
        self.tableWidget.setRowCount(len(result))

        # Если запись не нашлась — сообщаем и выходим
        if not result:
            self.statusBar().showMessage('Ничего не нашлось')
            con.close()
            return
        else:
            self.statusBar().showMessage(f"Нашлось {len(result)} записей")

        # Устанавливаем количество столбцов
        self.tableWidget.setColumnCount(len(result[0]))

        # Получаем названия столбцов из cursor.description
        # cursor.description — это список кортежей,
        # первый элемент каждого — имя столбца
        self.titles = [description[0] for description in cur.description]

        # Заполняем таблицу
        for i, elem in enumerate(result):
            for j, val in enumerate(elem):
                self.tableWidget.setItem(i, j, QTableWidgetItem(str(val)))

        # Очищаем словарь изменений (новая запись — чистый лист)
        self.modified = {}
        con.close()

    def load_classes(self):
        con = sqlite3.connect("school.db")
        con.row_factory = sqlite3.Row
        cur = con.cursor()
        rows = cur.execute("SELECT id, name FROM classes").fetchall()
        con.close()
        self.menu.addSeparator()
        for row in rows:
            action = QAction(row["name"], self)
            action.setData(row["id"])
            action.triggered.connect(self.on_class_selected)
            self.menu.addAction(action)

    def on_class_selected(self):
        action = self.sender()
        self.show_users(action.data())
        self.statusBar().showMessage(
            f"Класс: {action.text()} (id {action.data()})"
        )



if __name__ == '__main__':
    # До создания приложения: иначе на macOS меню уходит в системную
    # строку, а setNativeMenuBar(False) после загрузки формы даёт SIGSEGV.
    QApplication.setAttribute(Qt.ApplicationAttribute.AA_DontUseNativeMenuBar)
    app = QApplication(sys.argv)
    ex = MyWidget()
    ex.show()
    sys.exit(app.exec())




