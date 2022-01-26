#%% 1. Imports
import torch
from sequitur.models import CONV_LSTM_AE
from sequitur import quick_train
import pandas as pd


#%% 2. Models
train_set = [torch.randn(10, 5, 5) for _ in range(100)]
encoder, decoder, _, _ = quick_train(CONV_LSTM_AE, train_set, encoding_dim=4)

x = torch.randn(10, 5, 5)
z = encoder(x) # Tensor with shape [4]
x_prime = decoder(z) # Tensor with shape [10, 5, 5]

#%% 3. Models
from sequitur.models import LSTM_AE

model = LSTM_AE(
  input_dim=10,
  encoding_dim=4,
  h_dims=[8, 6],
  h_activ=None,
  out_activ=None
)

x = torch.randn(10) # Sequence of 10 numbers
z = model.encoder(x) # z.shape = [4]
x_prime = model.decoder(z) # x_prime.shape = [10]


#%%
import torch
from sequitur.models import CONV_LSTM_AE
from sequitur import quick_train

#%%
train_set = [torch.randn(10, 5, 5) for _ in range(100)]
encoder, decoder, _, _ = quick_train(CONV_LSTM_AE, train_set, encoding_dim=4)

# %%
from sequitur.models import LSTM_AE

model = LSTM_AE(
  input_dim=3,
  encoding_dim=7,
  h_dims=[64],
  h_activ=None,
  out_activ=None
)

x = torch.randn(10, 3) # Sequence of 10 3D vectors
z = model.encoder(x) # z.shape = [7]
x_prime = model.decoder(z, seq_len=10) # x_prime.shape = [10, 3]
# %% ------ Notebook
%reload_ext watermark
%watermark -v -p numpy,pandas,torch,arff2pandas

# %%
import torch

import copy
import numpy as np
import pandas as pd
import seaborn as sns
from pylab import rcParams
import matplotlib.pyplot as plt
from matplotlib import rc
from sklearn.model_selection import train_test_split

from torch import nn, optim

import torch.nn.functional as F
from arff2pandas import a2p


%matplotlib inline
%config InlineBackend.figure_format='retina'


#%% Prepare Target in data.

walk_frames = []
walk_frames.append(pd.read_csv('./Walk/01_Walk_Home.csv'))
walk_frames.append(pd.read_csv('./Walk/02_Walk.csv'))
walk_frames.append(pd.read_csv('./Walk/03_Office_Walk.csv'))
walk_frames.append(pd.read_csv('./Walk/04_Office_Walk.csv'))
walk_frames.append(pd.read_csv('./Walk/05_Travel.csv'))
# walk_frames.append(pd.read_csv('./Walk/walk-v3-bag-19RightSteps_IV_fast.csv'))
# walk_frames.append(pd.read_csv('./Walk/walk-slow-clearSurface-noSteep.csv'))

obj = walk_frames[4].copy()

Encoding_Key_Idle = 'Idle'
Encoding_Key_Walk = 'Walk'
Encoding_Key_Leg_Kick_Hit = 'Leg_Kick'

#%%
def fill_activity(data):
    result = data.copy()
    # new_columns = list(result.columns)
    # new_columns[-1] = 'target'
    # result.columns = new_columns
    result['activity'] = Encoding_Key_Walk
    return result

def fill_micro(df):
    data = df.copy()

    tempMicroDF = data[['T-Micro']].copy()
    MaxStampsInSecond = 10000
    tempMicroDF['T-Micro'] = tempMicroDF['T-Micro'].apply(lambda x: x-data['T-Micro'].iloc[0])
    # print(tempMicroDF.head(3000))
    tempMicroDF.shape[0]
    print(tempMicroDF.tail(1000))
    print(tempMicroDF.shape[0])
    MaxLength = tempMicroDF.shape[0]
    result = []
    for count in range(0, MaxLength):
        result.append(count)
    # tempMicroDF['T-Micro'].apply(lambda x: )
    print(pd.Series(result))
    tempMicroDF['T-Micro'] = pd.Series(result)
    data['T-Micro'] = tempMicroDF['T-Micro']
    return data
    # print(tempMicroDF.head())
    # print(tempMicroDF.tail())
obj = fill_micro(obj)
# obj = fill_activity(obj)

#%%
# obj.head()
def preprocessTimestamp(df):
    data = df.copy()

    tempMicroDF = data[['T-Micro', 'T-Sec']].copy()
    MaxStampsInSecond = 2000
    data['T-Sec'] = tempMicroDF['T-Sec'].apply(lambda x: x-data['T-Sec'].iloc[0])

    print(tempMicroDF.shape[0])

    groupby_seconds = tempMicroDF['T-Micro'].groupby(data['T-Sec'])
    countSamplingPerSecond = groupby_seconds.describe()['count'].to_numpy().tolist()
    scalar = (MaxStampsInSecond / countSamplingPerSecond[0]) / MaxStampsInSecond

    counter = 0
 
    samplingsLength = len(countSamplingPerSecond)
    for indexOfSeconds in range(0, samplingsLength):
        scalar = (MaxStampsInSecond / countSamplingPerSecond[indexOfSeconds]) / MaxStampsInSecond
        counter = int(countSamplingPerSecond[indexOfSeconds])
        innerIndex = 0
        subgroup = tempMicroDF.loc[tempMicroDF['T-Sec']==indexOfSeconds, 'T-Micro']
        print(subgroup.head())
        for idx in range(0, counter):
            # print('counter: ' + str(idx) + str(counter))
            subgroup.loc[idx] = idx * scalar
            

        tempMicroDF.loc[tempMicroDF['T-Sec']==indexOfSeconds, 'T-Micro'] = subgroup
        
        counter = 0

    data['Timestamp'] = tempMicroDF['T-Micro'] + tempMicroDF['T-Sec']
    data.drop(['T-Micro', 'T-Sec'], axis=1)    

    return data

obj = preprocessTimestamp(obj)
# obj.dtypes
# plot_sensors(obj, 'Walk')
#%% Plot

def plot_sensors(df, filename):
    temp_df = df.copy()

    X_label = 'Timestamp'
    fig,ax =  plt.subplots( 2, 2,
                        figsize = ( 10, 8))
    sns.lineplot( x = X_label, y = "piezo", 
                color = 'r', data = temp_df, 
                ax = ax[0][0])
    
    ax[0][0].tick_params(labelrotation = 25)
    sns.lineplot( x = X_label, y = "Acc-X", 
                color = 'g', data = temp_df,
                ax = ax[0][1])
    
    ax[0][1].tick_params(labelrotation = 25)
    sns.lineplot(x = X_label, y = "Acc-Y", 
                color = 'b', data = temp_df,
                ax = ax[1][0])
    
    ax[1][0].tick_params(labelrotation = 25)
    
    sns.lineplot(x = X_label, y = "Acc-Z",
                color = 'y', data = temp_df, 
                ax = ax[1][1])
    
    ax[1][1].tick_params(labelrotation = 25)
    fig.tight_layout(pad = 1.2)

    fig,ax =  plt.subplots( 2, 2,
                       figsize = ( 10, 8))
    sns.lineplot( x = X_label, y = "fsr-0", 
                color = 'r', data = temp_df, 
                ax = ax[0][0])
    
    ax[0][0].tick_params(labelrotation = 25)
    sns.lineplot( x = X_label, y = "fsr-1", 
                color = 'g', data = temp_df,
                ax = ax[0][1])
    
    ax[0][1].tick_params(labelrotation = 25)
    sns.lineplot(x = X_label, y = "fsr-2", 
                color = 'b', data = temp_df,
                ax = ax[1][0])
    
    ax[1][0].tick_params(labelrotation = 25)
    
    sns.lineplot(x = X_label, y = "fsr-3", 
                color = 'y', data = temp_df, 
                ax = ax[1][1])
    
    ax[1][1].tick_params(labelrotation = 25)
    fig.tight_layout(pad = 1.2)

    fig,ax =  plt.subplots( 2, 2,
                       figsize = ( 10, 8))
    sns.lineplot( x = X_label, y = "fsr-4", 
                color = 'r', data = temp_df, 
                ax = ax[0][0])
    
    ax[0][0].tick_params(labelrotation = 25)
    sns.lineplot( x = X_label, y = "fsr-5", 
                color = 'g', data = temp_df,
                ax = ax[0][1])
    
    ax[0][1].tick_params(labelrotation = 25)
    sns.lineplot(x = X_label, y = "fsr-6", 
                color = 'b', data = temp_df,
                ax = ax[1][0])
    
    ax[1][0].tick_params(labelrotation = 25)
    
    sns.lineplot(x = X_label, y = "fsr-7", 
                color = 'y', data = temp_df, 
                ax = ax[1][1])
    
    ax[1][1].tick_params(labelrotation = 25)
    fig.tight_layout(pad = 1.2)

plot_sensors(obj, 'walk-slow-clearSurface-noSteep')
#%%

sns.set(style='whitegrid', palette='muted', font_scale=1.2)

HAPPY_COLORS_PALETTE = ["#01BEFE", "#FFDD00", "#FF7D00", "#FF006D", "#ADFF02", "#8F00FF"]

sns.set_palette(sns.color_palette(HAPPY_COLORS_PALETTE))

rcParams['figure.figsize'] = 12, 8

RANDOM_SEED = 42
np.random.seed(RANDOM_SEED)
torch.manual_seed(RANDOM_SEED)

#%%
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

walk_frames = []
walk_frames.append(pd.read_csv('./Walk/01_Walk_Home.csv'))
walk_frames.append(pd.read_csv('./Walk/02_Walk.csv'))
walk_frames.append(pd.read_csv('./Walk/03_Office_Walk.csv'))
walk_frames.append(pd.read_csv('./Walk/04_Office_Walk.csv'))
walk_frames.append(pd.read_csv('./Walk/Walk_Slow_Clear_Surface_No_Steep.csv'))

walk_df = walk_frames[3].copy()

train = walk_df.iloc[20000:55000]
test = walk_df.iloc[55001:70000]

# %%
df = train.append(test)
df = df.sample(frac=1.0)
df.shape
# %%
CLASS_NORMAL = 1
class_names = ['walk', 'idle', 'Hit']

# %%
def set_activity(data):
    file_name_with_activity = '_activity.csv'
    filename = '04_Office_Walk' + file_name_with_activity
    data['user-activity'] = class_names[0]
    new_columns = list(data.columns)
    new_columns[-1] = 'target'
    data.columns = new_columns
    # print(data.head())
    return data

obj = set_activity(obj)
#%% set anomaly
def set_anomaly(data):
    file_name_with_activity = '_activity.csv'
    filename = '04_Office_Walk' + file_name_with_activity    
    data['target'].iloc[72000:78000] = class_names[1]
    # new_columns = list(data.columns)
    # data.columns = new_columns
    print(data.tail(400))
    return data

obj = set_anomaly(obj)
# data = set_activity(obj)

#%%
obj = obj.drop(labels='target', axis=1)
#%%
normal_df = obj.copy()
NormalClass = class_names[0]
AbnormalClass = class_names[2]
normal_df = normal_df[normal_df.target == NormalClass].drop(labels='target', axis=1)
normal_df.shape

#%%
abnormal_df = obj.copy()
anomaly_df = abnormal_df[abnormal_df.target != AbnormalClass].drop(labels='target', axis=1)
anomaly_df.shape

#%%
print(anomaly_df.head())

#%%
train_df, val_df = train_test_split(normal_df, test_size=0.15, random_state=RANDOM_SEED)
val_df, test_df = train_test_split( val_df, test_size=0.33, random_state=RANDOM_SEED)

#%%
def create_dataset(df):
    sequences = df.astype(np.float32).to_numpy().tolist()
    dataset = [torch.tensor(s).unsqueeze(1).float() for s in sequences]
    n_seq, seq_len, n_features = torch.stack(dataset).shape

    return dataset, seq_len, n_features

#%%
train_dataset, seq_len, n_features = create_dataset(train_df)

val_dataset, _, _ = create_dataset(val_df)

test_normal_dataset, _, _ = create_dataset(test_df)

test_anomaly_dataset, _, _ = create_dataset(anomaly_df)

#%%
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

#%%
class RecurrentAutoencoder(nn.Module):

    def __init__(self, seq_len, n_features, embedding_dim=64):
        super(RecurrentAutoencoder, self).__init__()
        self.encoder = Encoder(seq_len, n_features, embedding_dim).to(device)
        self.decoder = Decoder(seq_len, embedding_dim, n_features).to(device)

    def forward(self, x):
        x = self.encoder(x)
        x = self.decoder(x)

        return x

#%%
model = RecurrentAutoencoder(seq_len, n_features, 128)

model = model.to(device)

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

#%%
model, history = train_model(

  model,

  train_dataset,

  val_dataset,

  n_epochs=150

)
# %%
