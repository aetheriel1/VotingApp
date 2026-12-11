import csv
from PyQt6.QtGui import *
from PyQt6.QtWidgets import *
from gui import *


class Logic(QMainWindow, Ui_MainWindow):
    def __init__(self) -> None:
        '''sets up the voting app window and connects the submit button.'''
        super().__init__()
        self.setupUi(self)
        self._votes_file = 'votes.csv'
        self.button_submit.clicked.connect(lambda: self.submit())

    def submit(self) -> None:
        '''checks the voter id and saves the vote.'''
        voter_id = self.input_voter_id.text().strip()
        # AI helped with the check for exactly four digits (0 through 9) (could've just googled this too easier than I thought)
        if len(voter_id) != 4 or not voter_id.isascii() or not voter_id.isdigit():
            self._show_message('Enter a 4-digit voter ID.', 'red')
            self.input_voter_id.setFocus()
            return

        selected_candidate = self.group_candidates.checkedButton()
        if selected_candidate is None:
            self._show_message('Please select a candidate.', 'red')
            return

        # AI helped group the possible file and CSV errors in one except block (couldn't recall from previous lab, but ended up re-learning)
        try:
            saved = self._save_vote(voter_id, selected_candidate.text())
        except (OSError, csv.Error, ValueError):
            self._show_message('Could not save your vote.', 'red')
            return

        if not saved:
            self._show_message('This ID has already voted.', 'red')
            self.input_voter_id.setFocus()
            return

        self.input_voter_id.clear()
        self.group_candidates.setExclusive(False)
        selected_candidate.setChecked(False)
        self.group_candidates.setExclusive(True)
        self._show_message('Vote saved!', 'green')
        self.input_voter_id.setFocus()

    def _read_votes(self) -> dict[str, str]:
        '''reads the votes from the csv file.'''
        # AI helped use csv.reader with strict parsing and build the dictionary b/c I was a bit confused.
        # each voter id is a key and the candidate they voted for is its value.
        try:
            csv_file = open(self._votes_file, 'r', newline='', encoding='utf-8')
        except FileNotFoundError:
            return {}

        with csv_file:
            reader = csv.reader(csv_file, strict=True)
            return {voter_id: candidate for voter_id, candidate in reader}

    def _save_vote(self, voter_id: str, candidate: str) -> bool:
        '''saves the vote if the voter id has not been used.'''
        if voter_id in self._read_votes():
            return False

        with open(self._votes_file, 'a', newline='', encoding='utf-8') as csv_file:
            writer = csv.writer(csv_file)
            writer.writerow([voter_id, candidate])

        return True

    def _show_message(self, message: str, color: str) -> None:
        '''shows the message in the given color.'''
        self.label_message.setText(message)
        self.label_message.setStyleSheet(f'color: {color};')

    # AI helped use closeEvent and QMessageBox to show the tally when the app closes to add an extra feature
    def closeEvent(self, event: QCloseEvent) -> None:
        '''shows the vote totals when the app closes.'''
        try:
            votes = self._read_votes()
        except (OSError, csv.Error, ValueError):
            QMessageBox.warning(self, 'Vote Totals', 'Could not read saved votes.')
        else:
            candidates = list(votes.values())
            jane_votes = candidates.count(self.radio_jane.text())
            john_votes = candidates.count(self.radio_john.text())
            QMessageBox.information(
                self,
                'Vote Totals',
                f'Jane Doe: {jane_votes}\nJohn Smith: {john_votes}\nTotal: {len(votes)}',)

        super().closeEvent(event)
