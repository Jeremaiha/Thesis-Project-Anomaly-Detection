import dask
import dask.dataframe as dd
from dask.distributed import Future



def preprocess(future_ddf) -> Future:
    print('preprocessed dask df')
    print(future_ddf.head(3))
    return future_ddf