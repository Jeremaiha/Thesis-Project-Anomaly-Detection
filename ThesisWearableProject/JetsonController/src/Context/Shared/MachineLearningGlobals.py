#%%

import stumpy
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from itertools import cycle, combinations
from matplotlib.patches import Rectangle
from scipy.cluster.hierarchy import linkage, dendrogram
from scipy.special import comb
from dask.distributed import Future

from fdasrsf import fPCA, time_warping, fdawarp, fdahpca

MODEL_PATH = 'model.pth'

def train():
    print('train')
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = RecurrentAutoencoder(seq_len, n_features, 128)
    model = model.to(device)
    model, history = train_model(model, train_dataset, val_dataset, n_epochs=150)
    
    torch.save(model, MODEL_PATH)

def validate():
    print('validate')

def predict():
    print('predict')
