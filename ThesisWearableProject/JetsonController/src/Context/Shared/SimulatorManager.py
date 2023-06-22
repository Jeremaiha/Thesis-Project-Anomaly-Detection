from ..ManagerProtocol import ManagerProtocol
import csv
import os
import pandas as pd


class SimulatorManager(ManagerProtocol):
    
    def __init__(self):
        self.batch_size = 4000
        self.current_directory = os.path.dirname(os.path.abspath(__file__))
        self.data_directory = os.path.join(self.current_directory, "Data/Anomaly")
        self.csv_files = []
        self.current_csv_file = None
        self.current_csv_reader = None
        self.batch_placeholder = []

    def init_csv_files(self):
        self.csv_files = []
        if os.path.exists(self.data_directory) and os.path.isdir(self.data_directory):
            for filename in os.listdir(self.data_directory):
                if filename.endswith(".csv"):
                    self.csv_files.append(os.path.join(self.data_directory, filename))
                    print('Found csv: '+ filename)

    def close_csv_file(self):
        if self.current_csv_file:
            self.current_csv_file.close()
            self.current_csv_file = None
            self.current_csv_reader = None

    def init_csv_reader(self, csv_file_path):
        self.current_csv_file = pd.read_csv(csv_file_path)

    def _run(self):
        if not self.csv_files and self.current_csv_file is None:
            return

        if self.current_csv_file is None or self.current_csv_file.empty:
            self.close_csv_file()
            if self.csv_files:
                csv_file_path = self.csv_files.pop(0)
                self.init_csv_reader(csv_file_path)
            else:
                return

        while len(self.batch_placeholder) < self.batch_size and not self.current_csv_file.empty:
            try:
                row = self.current_csv_file.iloc[0]  # Get the first row
                self.batch_placeholder.append(row.to_dict())  # Assuming that row is a series
                self.current_csv_file = self.current_csv_file.iloc[1:]  # Remove the first row
            except IndexError:
                self.close_csv_file()
                if self.csv_files:  # If more files are available, initiate the next one
                    csv_file_path = self.csv_files.pop(0)
                    self.init_csv_reader(csv_file_path)

    def get_next_batch(self):
        if len(self.batch_placeholder) < self.batch_size and (self.csv_files or self.current_csv_file is not None):
            while len(self.batch_placeholder) < self.batch_size and not self.current_csv_file.empty:
                try:
                    row = self.current_csv_file.iloc[0]  # Get the first row
                    self.batch_placeholder.append(row.to_dict())  # Assuming that row is a series
                    self.current_csv_file = self.current_csv_file.iloc[1:]  # Remove the first row
                except IndexError:
                    self.close_csv_file()
                    if self.csv_files:  # If more files are available, initiate the next one
                        csv_file_path = self.csv_files.pop(0)
                        self.init_csv_reader(csv_file_path)

        batch = self.batch_placeholder[:self.batch_size]
        self.batch_placeholder = self.batch_placeholder[self.batch_size:]
        df = pd.DataFrame(batch)
        fsr_columns = [col for col in df.columns if 'fsr' in col.lower()]
        return df[fsr_columns]

    def _start(self):
        self.init_csv_files()
        self._run()

    def _restart(self):
        self.close_csv_file()
        self.init_csv_files()
        self._run()