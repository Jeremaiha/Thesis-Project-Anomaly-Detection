#%% 
from fastai.test_utils import Learner
# from fastai.basic_data import DataBunch
# from fastai.callbacks import *
from fastai.vision import *

import numpy as np
import pandas as pd
import os
import time
import gc
import random
from tqdm._tqdm_notebook import tqdm_notebook as tqdm
from keras.preprocessing import text, sequence
import torch
from torch import nn
from torch.utils import data
from torch.nn import functional as F





#%% ---------------------------------------------------------------
class LMModel6(nn.Module):
    def __init__(self, vocab_sz, n_hidden, n_layers):
        super(LMModel6, self).__init__()

        self.i_h = nn.Embedding(vocab_sz, n_hidden)
        self.rnn = nn.LSTM(n_hidden, n_hidden, n_layers, batch_first=True)
        self.h_o = nn.Linear(n_hidden, vocab_sz)
        
        self.h = [torch.zeros(n_layers, n_hidden) for _ in range(2)]
    
    def forward(self, x):
        res,h = self.rnn(self.i_h(x), self.h)
        self.h = [h_.detach() for h_ in h]
        return self.h_o(res)
    
    def reset(self):
        for h in self.h: h.zero_()

#%%
from fastai.vision.all import *
from fastai.test_utils import Learner
learn = Learner(fist_hit_df['fsr-2'], LMModel6(2000, 64, 2), train_bn=False,
loss_func=CrossEntropyLossFlat(),
metrics=accuracy, cbs=ModelResetter)
learn.fit_one_cycle(15, 1e-2)
# %%
min(pred_losses)
# %%