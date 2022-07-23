import sys, os
import pandas as pd
import glob
import time
import abc
import stumpy
import numpy as np
import numpy.testing as npt


class ML_MassModel(abc.ABC):

    # Life-Cycle

    def __init__(self):
        full_path = os.path.realpath(__file__)
        dataDirectory = os.path.dirname(full_path) + '/v2-10Pushups.csv'
        self._pushups = pd.read_csv(dataDirectory)
        # Put other data which you can take marks out.


    def __del__(self):
        print('Destructor call.')

    # Features

    def scan_stream_activity_pushups(self, stream_df):
        query_df = pd.DataFrame()
        distance_profile = stumpy.mass(Q_df, T_df)

        idx = np.argmin(distance_profile) # nearest neighbour

        Q_z_norm = stumpy.core.z_norm(query_df.values)
        nn_z_norm = stumpy.core.z_norm(stream_df.values[idx:idx+len(Q_df)])

        k = 2
        idxs = np.argpartition(distance_profile, k)[:k]
        idxs = idxs[np.argsort(distance_profile[idxs])]
    
        matches = stumpy.match(Q_df, T_df)
        # Since MASS computes z-normalized Euclidean distances, we should z-normalize our subsequences before plotting
        Q_z_norm = stumpy.core.z_norm(Q_df.values)


        matches_improved_max_distance = stumpy.match(Q_df, T_df, max_distance=lambda D: max(np.mean(D) - 4 * np.std(D), np.min(D)))

        # Since MASS computes z-normalized Euclidean distances, we should z-normalize our subsequences before plotting
        Q_z_norm = stumpy.core.z_norm(Q_df.values)

        m = query_df.size
        # To set the exclusion zone to zero, set the denominator to np.`inf`
        stumpy.config.STUMPY_EXCL_ZONE_DENOM = np.inf

        matches_top_2 = stumpy.match(
            query_df,
            stream_df,
            max_distance=np.inf, # set the threshold to infinity include all subsequences
            max_matches=2,      # find the top 16 matches
        )

        stumpy.config.STUMPY_EXCL_ZONE_DENOM = 4 # Reset the denominator to its default value

        # result = npt.assert_equal(matches_top_16[:,1], idxs)
        # print(result)

        naive_distance_profile = self.compute_naive_distance_profile(np.array(query_df.values.tolist()), np.array(stream_df.values.tolist()))
        # result = npt.assert_almost_equal(naive_distance_profile, distance_profile)

        reduced_norm_dist = Q_z_norm - nn_z_norm
        self.score_frame_via_pattern_recognition(reduced_norm_dist, matches_top_2, idxs, naive_distance_profile, distance_profile)
        
        # Score given by asserts and mean, distances max\min.

    # Helpers

    def score_frame_via_pattern_recognition(self, reduced_norm_dist, matches_top_2, idxs, naive_distance_profile, distance_profile):
        assert_weight = 0.4
        total_score = 0

        result = npt.assert_equal(matches_top_2[:,1], idxs)
        if result == None:
            total_score += assert_weight/2

        result = npt.assert_almost_equal(naive_distance_profile, distance_profile)
        if result == None:
            total_score += assert_weight/2

        total_score += self.score_norm_dist_params(reduced_norm_dist)
        return total_score

    def score_norm_distance(self, perct_scalar, reduced_norm_dist):
        max_dist = max(reduced_norm_dist)
        min_dist = min(reduced_norm_dist)
        mean_dist = reduced_norm_dist.mean()
        median_dist = pd.DataFrame(reduced_dist).median()[0]
        
        x = np.arange(0, 100, 0.01)
        y = 1 - expon.cdf(x, 0, 20)
        
        max_dist_percent = self.percent_via_distance(x,y, max_dist)
        min_dist_percent = self.percent_via_distance(x,y, min_dist)
        mean_dist_percent = self.percent_via_distance(x,y, mean_dist)
        median_dist_percent = self.percent_via_distance(x,y, median_dist)
        part_scalar = perct_scalar/4
        return part_scalar * (max_dist_percent + min_dist_percent + mean_dist_percent + median_dist_percent)

    def percent_via_distance(self, x, y, value):
        dist_value = abs(value)
        min_frame_score = -1
        epsilon = 1
        if dist_value >= 100:
            return 0
        result = np.where(np.logical_and(x >= dist_value-epsilon, x <= dist_value+epsilon))
        if len(result[0])!=0:
            distribution_index = result[0][0]
            return y[distribution_index]
        return min_frame_score

    def compute_naive_distance_profile(self, Q, T):
        Q = Q.copy()
        T = T.copy()
        n = len(T)
        m = len(Q)
        naive_distance_profile = np.empty(n - m + 1)

        start = time.time()
        Q = stumpy.core.z_norm(Q)
        for i in range(n - m + 1):
            naive_distance_profile[i] = np.linalg.norm(Q - stumpy.core.z_norm(T[i:i+m]))
        naive_elapsed_time = time.time()-start

        print(f"For n = {n} and m = {m}, the naive algorithm takes {np.round(naive_elapsed_time, 2)}s to compute the distance profile")

        return naive_distance_profile
