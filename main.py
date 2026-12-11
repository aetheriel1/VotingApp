from PyQt6.QtWidgets import QApplication
from logic import Logic


def main() -> None:
    ''' opens the voting app.'''
    application = QApplication([])
    window = Logic()
    window.show()
    application.exec()


if __name__ == '__main__':
    main()

