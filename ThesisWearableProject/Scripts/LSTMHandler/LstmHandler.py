#%%
import torch
import copy
import numpy as np
import pandas as pd
import seaborn as sns
from pylab import rcParams
import matplotlib.pyplot as plt
from matplotlib import rc
from sklearn.model_selection import train_test_split
from scipy.stats import zscore
from torch import nn, optim

import torch.nn.functional as F
from arff2pandas import a2p


%matplotlib inline
%config InlineBackend.figure_format='retina'

sns.set(style='whitegrid', palette='muted', font_scale=1.2)

HAPPY_COLORS_PALETTE = ["#01BEFE", "#FFDD00", "#FF7D00", "#FF006D", "#ADFF02", "#8F00FF"]

sns.set_palette(sns.color_palette(HAPPY_COLORS_PALETTE))

####
#   Create lstm with score column of different experiments of walk.
###

rcParams['figure.figsize'] = 12, 8

RANDOM_SEED = 42
np.random.seed(RANDOM_SEED)
torch.manual_seed(RANDOM_SEED)

# %%
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

#%%
fsr_key = 'fsr-5'
walk_df = pd.read_csv('./walk-v3-bag-20RightSteps_III_fast-walk.csv')
walk_df[fsr_key].iloc[4800:10000].rolling(window=300).mean().plot()

#%%
norm_walk_df = zscore(walk_df)
# norm_walk_df[fsr_key].iloc[4800:33000]
# norm_walk_df = norm_walk_df[['fsr-1', 'fsr-2', 'fsr-3', 'fsr-4']]
norm_walk_df = norm_walk_df[['fsr-4', 'fsr-3', 'fsr-7', 'fsr-8']].iloc[5000:33000].rolling(window=300).mean().dropna()
# norm_walk_df = norm_walk_df[['piezo', 'acc-x', 'acc-y', 'acc-z']].iloc[10000:15000]
# norm_walk_df.plot(x='Timestamp', y='Z-Norm(Walk)')
plt.plot(norm_walk_df)
plt.xlabel('Timestamp')
plt.ylabel('Z-Norm(Walk)')
plt.show()
#%%
# shot_df = pd.read_csv('./exp4_shot1_target3_2k_shots.csv')
# walk_df = pd.read_csv('./walk-v3-bag-20RightSteps_III_fast-walk.csv')
# pushups_df = pd.read_csv('./v2-10Pushups.csv')

# shot_df = shot_df.rolling(window=1000).mean()
# pushups_df = pushups_df.iloc[2000:].rolling(window=2000).mean()
# pushups_df = pushups_df.dropna()

# pushups_df['fsr-3'].plot()
# pushups_df['fsr-4'].plot()
# walk_df = walk_df.rolling(window=1000).mean()
#%%
shirt_walk_df = pd.read_csv('./01_shirt_walk.csv')
shirt_walk_df['fsr-3'].plot()

#%%
fist_hit_df = pd.read_csv('./03_fistHit.csv')
fist_hit_df = zscore(fist_hit_df)
fist_hit_df = fist_hit_df.rolling(window=300).mean().dropna()
fist_hit_df = fist_hit_df.iloc[5000:10000]
fist_hit_df = fist_hit_df[['fsr-1', 'fsr-2', 'fsr-3', 'fsr-4']]
fist_hit_df[['fsr-1', 'fsr-2', 'fsr-3', 'fsr-4']].plot()

#%%
pushups_df['fsr-3'].plot()
shot_df = shot_df.iloc[40000:82000]
walk_df = walk_df.iloc[2000:31000]

#%%
shot_df['fsr-7'].plot()

# %%
# shot_df['fsr-7'].plot()
walk_df['fsr-4'].plot()
walk_df['fsr-3'].plot()
walk_df['fsr-7'].plot()

#%%
# train = walk_df['fsr-7']
# test  = walk_df['fsr-3']
train = pushups_df['fsr-3']
test  = pushups_df['fsr-4']

# %%
# df = walk_df[['fsr-4']].iloc[4800:33000]
# df = walk_df[['fsr-4']].iloc[4800:7000].rolling(window=100).mean().dropna()
# df = norm_walk_df[['fsr-4']].iloc[10000:15000].rolling(window=300).mean().dropna()
df = fist_hit_df[['fsr-2']].iloc[2000:6000].rolling(window=300).mean().dropna()
df = df.sample(frac=1.0)
df.shape
df.head()
# %%

df['target'] = 1
# %%
df.sample()
# %%
CLASS_NORMAL = 1

class_names = ['Walk']

def plot_time_series_class(data, class_name, ax, n_steps=10):
  time_series_df = pd.DataFrame(data)

  smooth_path = time_series_df.rolling(n_steps).mean()
  path_deviation = 2 * time_series_df.rolling(n_steps).std()

  under_line = (smooth_path - path_deviation)[0]
  over_line = (smooth_path + path_deviation)[0]

  ax.plot(smooth_path, linewidth=2)
  ax.fill_between(
    path_deviation.index,
    under_line,
    over_line,
    alpha=.125
  )
  ax.set_title(class_name)
# %%
classes = df.target.unique()

fig, axs = plt.subplots(
  nrows=len(classes) // 3 + 1,
  ncols=3,
  sharey=True,
  figsize=(14, 8)
)

for i, cls in enumerate(classes):
  ax = axs.flat[i]
  data = df[df.target == cls] \
    .drop(labels='target', axis=1) \
    .mean(axis=0) \
    .to_numpy()
  plot_time_series_class(data, class_names[i], ax)

fig.delaxes(axs.flat[-1])
fig.tight_layout()
# %%
normal_df = df[df.target == 1].drop(labels='target', axis=1)
normal_df.shape
# %%
# normal_df = fist_hit_df['fsr-2']
#%%
# anomaly_df = shot_df[['fsr-7']]
# anomaly_df.shape# %%

#%%

normal_df = norm_walk_df
# normal_df = fist_hit_df

# %%
train_df, val_df = train_test_split(
  normal_df,
  test_size=0.15,
  random_state=RANDOM_SEED
)

val_df, test_df = train_test_split(
  val_df,
  test_size=0.33, 
  random_state=RANDOM_SEED
)
# %%
def create_dataset(df):

  sequences = df.astype(np.float32).to_numpy().tolist()

  dataset = [torch.tensor(s).unsqueeze(1).float() for s in sequences]

  n_seq, seq_len, n_features = torch.stack(dataset).shape

  return dataset, seq_len, n_features
# %%
train_dataset, seq_len, n_features = create_dataset(train_df)
val_dataset, _, _ = create_dataset(val_df)
test_normal_dataset, _, _ = create_dataset(test_df)
# test_anomaly_dataset, _, _ = create_dataset(anomaly_df)
# %%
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
# %%
class RecurrentAutoencoder(nn.Module):

  def __init__(self, seq_len, n_features, embedding_dim=64):
    super(RecurrentAutoencoder, self).__init__()

    self.encoder = Encoder(seq_len, n_features, embedding_dim).to(device)
    self.decoder = Decoder(seq_len, embedding_dim, n_features).to(device)

  def forward(self, x):
    x = self.encoder(x)
    x = self.decoder(x)

    # x = nn.Linear(self.hidden_dim, n_features)
    # x = nn.Softmax(dim=1)

    return x
# %%
model = RecurrentAutoencoder(seq_len, n_features, 256)
model = model.to(device)
# %%
def train_model(model, train_dataset, val_dataset, n_epochs):
  optimizer = torch.optim.Adam(model.parameters(), lr=1e-3)
  criterion = nn.L1Loss(reduction='sum').to(device)
  history = dict(train=[], val=[])

  best_model_wts = copy.deepcopy(model.state_dict())
  best_loss = 10000.0
  
  for epoch in range(1, n_epochs + 1):
    model = model.train()

    train_losses = []
    for seq_true in train_dataset:
      optimizer.zero_grad()

      seq_true = seq_true.to(device)
      seq_pred = model(seq_true)

      loss = criterion(seq_pred, seq_true)

      loss.backward()
      optimizer.step()

      train_losses.append(loss.item())

    val_losses = []
    model = model.eval()
    with torch.no_grad():
      for seq_true in val_dataset:

        seq_true = seq_true.to(device)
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
# %%
model, history = train_model(
  model, 
  train_dataset, 
  val_dataset,
  n_epochs=5
)
# %%
ax = plt.figure().gca()

ax.plot(history['train'])
ax.plot(history['val'])
plt.ylabel('Loss')
plt.xlabel('Epoch')
plt.legend(['train', 'test'])
plt.title('Loss over training epochs')
plt.show()
# %%
MODEL_PATH = 'model.pth'

torch.save(model, MODEL_PATH)
# %%
def predict(model, dataset):
  predictions, losses = [], []
  criterion = nn.L1Loss(reduction='mean').to(device)
  with torch.no_grad():
    model = model.eval()
    for seq_true in dataset:
      seq_true = seq_true.to(device)
      seq_pred = model(seq_true)

      loss = criterion(seq_pred, seq_true)

      predictions.append(seq_pred.cpu().numpy().flatten())
      losses.append(loss.item())
  return predictions, losses
# %%
# model = torch.load(MODEL_PATH)
_, losses = predict(model, train_dataset)

sns.distplot(losses, bins=50, kde=True)
# %%
THRESHOLD = 30
# %%
predictions, pred_losses = predict(model, test_normal_dataset)
sns.distplot(pred_losses, bins=50, kde=True)
# sns.distplot(predictions, bins=50, kde=True)
# %%
correct = sum(l <= THRESHOLD for l in pred_losses)
print(f'Correct normal predictions: m {correct}/{len(test_normal_dataset)}')
# %%
df = pd.DataFrame (pred_losses, columns = ['pred_loss'])
# df.plot()
df['pred_loss'].max()
# %%
df = pd.DataFrame (predictions[3], columns = ['predictions'])
df.plot()
# %%
import math
sum(list(map(lambda p_y: math.log(p_y), predictions)))
# %% Fast AI
# from torch import nn.CrossEntropyLossFlat
#%%
from scipy.stats import norm

ax = sns.distplot(pred_losses, fit=norm, kde=True)

# %%
data = list(norm.pdf(pred_losses))
pd.DataFrame(data, columns=['pdf']).plot()
# %%

# %
# %%
predictions[0]