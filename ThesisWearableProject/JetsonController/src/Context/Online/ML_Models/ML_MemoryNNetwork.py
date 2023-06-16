#%%
import numpy as np
import pandas as pd
import seaborn as sns  # visualization library
import matplotlib.pyplot as plt  # another visualization library
import scipy.stats as stats
import math
from scipy.stats import expon
import time
import abc
from .ML_ModelProtocol import *
import torch
from torch import nn
from sklearn.model_selection import train_test_split
import copy
import matplotlib.pyplot as plt
import seaborn as sns


class ML_MemoryNNetwork(ML_ModelProtocol):

    # Life Cycle
    def __init__(self):
        self._state = ModelState.Start
        self._input = None
        self._processed_data = None
        self._predictions = dict()

        # Set random seed
        RANDOM_SEED = 42
        np.random.seed(RANDOM_SEED)
        torch.manual_seed(RANDOM_SEED)

        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

        self.model = None

    def _feed_with_data(self, data) -> None:        
        self._input = data

    def _assemble(self) -> None:
        train_df, val_df, seq_len, n_features = self._prepare_dataset(self._input)

        self.model = RecurrentAutoencoder(seq_len, n_features, 256)
        self.model = self.model.to(self.device)

        self.model, _ = self._train_model(self.model, train_df, val_df, n_epochs=5)

    def _predict(self, model, dataset):
        predictions, losses = [], []
        criterion = nn.L1Loss(reduction='mean').to(self.device)
        with torch.no_grad():
            model = model.eval()
            for seq_true in dataset:
                seq_true = seq_true.to(self.device)
                seq_pred = model(seq_true)

                loss = criterion(seq_pred, seq_true)

                predictions.append(seq_pred.cpu().numpy().flatten())
                losses.append(loss.item())
        return predictions, losses

    @property
    def state(self) -> ModelState:
        return self._state

    # Features
    def _prepare_dataset(self, df):
        # Split the dataset into train, validation, and test sets
        train_df, val_df = train_test_split(df, test_size=0.15, random_state=self.RANDOM_SEED)
        val_df, test_df = train_test_split(val_df, test_size=0.33, random_state=self.RANDOM_SEED)

        # Create datasets
        train_dataset, seq_len, n_features = self._create_dataset(train_df)
        val_dataset, _, _ = self._create_dataset(val_df)
        test_normal_dataset, _, _ = self._create_dataset(test_df)

        return train_df, val_df, seq_len, n_features

    def _train_model(self, model, train_dataset, val_dataset, n_epochs):
        optimizer = torch.optim.Adam(model.parameters(), lr=1e-3)
        criterion = nn.L1Loss(reduction='sum').to(self.device)
        history = dict(train=[], val=[])

        best_model_wts = copy.deepcopy(model.state_dict())
        best_loss = 10000.0

        for epoch in range(1, n_epochs + 1):
            model = model.train()

            train_losses = []
            for seq_true in train_dataset:
                optimizer.zero_grad()

                seq_true = seq_true.to(self.device)
                seq_pred = model(seq_true)

                loss = criterion(seq_pred, seq_true)

                loss.backward()
                optimizer.step()

                train_losses.append(loss.item())

            val_losses = []
            model = model.eval()
            with torch.no_grad():
                for seq_true in val_dataset:
                    seq_true = seq_true.to(self.device)
                    seq_pred = model(seq_true)

                    loss = criterion(seq_pred, seq_true)
                    val_losses.append(loss.item())

            train_loss = np.mean(train_losses)
            val_loss = np.mean(val_losses)

            history['train'].append(train_loss)
            history['val'].append(val_loss)

            if val_loss < best_loss:
                best_loss = val_loss
                best_model_wts = copy.deepcopy(model.state_dict())

            print(f'Epoch {epoch}: train loss {train_loss} val loss {val_loss}')

        model.load_state_dict(best_model_wts)
        return model.eval(), history

    def _create_dataset(self, df):
        sequences = df.astype(np.float32).to_numpy().tolist()
        dataset = [torch.tensor(s).unsqueeze(1).float() for s in sequences]
        n_seq, seq_len, n_features = torch.stack(dataset).shape

        return dataset, seq_len, n_features

    def __del__(self):
        pass


class Encoder(nn.Module):

  def __init__(self, seq_len, n_features, embedding_dim=64):
    super(Encoder, self).__init__()

    self.seq_len, self.n_features = seq_len, n_features
    self.embedding_dim, self.hidden_dim = embedding_dim, 2 * embedding_dim

    self.rnn1 = nn.LSTM(
      input_size=n_features,
      hidden_size=self.hidden_dim,
      num_layers=1,
      batch_first=True
    )
    
    self.rnn2 = nn.LSTM(
      input_size=self.hidden_dim,
      hidden_size=embedding_dim,
      num_layers=1,
      batch_first=True
    )

  def forward(self, x):
    x = x.reshape((1, self.seq_len, self.n_features))

    x, (_, _) = self.rnn1(x)
    x, (hidden_n, _) = self.rnn2(x)

    return hidden_n.reshape((self.n_features, self.embedding_dim))
# %%
class Decoder(nn.Module):

  def __init__(self, seq_len, input_dim=64, n_features=1):
    super(Decoder, self).__init__()

    self.seq_len, self.input_dim = seq_len, input_dim
    self.hidden_dim, self.n_features = 2 * input_dim, n_features

    self.rnn1 = nn.LSTM(
      input_size=input_dim,
      hidden_size=input_dim,
      num_layers=1,
      batch_first=True
    )

    self.rnn2 = nn.LSTM(
      input_size=input_dim,
      hidden_size=self.hidden_dim,
      num_layers=1,
      batch_first=True
    )

    self.output_layer = nn.Linear(self.hidden_dim, n_features)

  def forward(self, x):
    x = x.repeat(self.seq_len, self.n_features)
    x = x.reshape((self.n_features, self.seq_len, self.input_dim))

    x, (hidden_n, cell_n) = self.rnn1(x)
    x, (hidden_n, cell_n) = self.rnn2(x)
    x = x.reshape((self.seq_len, self.hidden_dim))

    return self.output_layer(x)
class RecurrentAutoencoder(nn.Module):

  def __init__(self, seq_len, n_features, embedding_dim=64):
    super(RecurrentAutoencoder, self).__init__()
    self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    self.encoder = Encoder(seq_len, n_features, embedding_dim).to(self.device)
    self.decoder = Decoder(seq_len, embedding_dim, n_features).to(self.device)

  def forward(self, x):
    x = self.encoder(x)
    x = self.decoder(x)
    return x