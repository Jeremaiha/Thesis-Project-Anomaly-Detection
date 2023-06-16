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

class ML_SelfMind(ML_ModelProtocol):

    # Life Cycle
    def __init__(self):
        self._state = ModelState.Start
        self._input = None
        self._processed_data = None
        self._predictions = dict()

    def _feed_with_data(self, data) -> bool:
        if data is None:
            self._state = ModelState.Blocked
            return False

        self._state = ModelState.Complutable
        return True

    def _assemble(self) -> bool:
        if self._state is not ModelState.Complutable:
            return False
        self._state = ModelState.Computing

        self._state = ModelState.Complutable
        return True

    def _predict(self) -> dict:
        if self._state is not ModelState.Complutable:
            return dict()

        self._state = ModelState.Done
        return self._predictions

    def __del__(self):
        self._state = ModelState.Start

    def state(self) -> ModelState:
        return self._state

    def _teensy_detect_activity_self(self, current_frame):
        result = self._SelfMind.scan_stream_activity_walk(current_frame)
        maxWalkScore = result['Activity-Walk'].max()
        print('Walk Score:' + str(maxWalkScore))

    def _teensy_detect_anomaly_self(self, current_frame):
        result = self._SelfMind.scan_stream_hit(current_frame)
        maxHitScore = result['Anomaly-Hit'].max()
        print('Max Hit Score: ' + str(maxHitScore))

    # Features

    def scan_stream_hit(self, data_frame):
        number_of_rows = data_frame.shape[0]
        fifo_length = 1000
        cumulative_score_df = None
        count = 0
        fsr_resistance = 800 # 800k Ohm
        all_keys = list(data_frame.columns)
        fsr_keys = list(filter(self.is_fsr_key, all_keys))
        
        for fifo_index in range(0, number_of_rows-fifo_length, 1):
            start = time.time()
            print('index: ' + str(fifo_index))
            fifo_frame = data_frame.iloc[fifo_index:fifo_index+fifo_length]

            filtered_fsr_keys = self.__get_sanity_keys(fifo_frame, fsr_keys)
            fsr_keys = filtered_fsr_keys # Optimization: Don't check deleted keys again.
            prob_hit_by_fsr = dict(zip(filtered_fsr_keys, zip(len(filtered_fsr_keys) * [0])))
            
            for fsr_key in filtered_fsr_keys:
                nonoutlier_frame = self.__convert_to_voltage(fifo_frame[fsr_key], fsr_resistance)
                nonoutlier_frame = self.__scan_stream_outliers(nonoutlier_frame)
                nonoutlier_frame = self.__scan_grubb_outliers(nonoutlier_frame)
                nonoutlier_frame = nonoutlier_frame.rolling(window=200).mean().dropna()
                frame_score = self.__score_frame(nonoutlier_frame)
                prob_hit_by_fsr[fsr_key] = frame_score

            # Final Score for all.
            ordered_prob_hit_by_fsr = {key: val for key, val in sorted(prob_hit_by_fsr.items(), key = lambda ele: ele[1], reverse=True)}
            final_score = self.__score_fsrs(ordered_prob_hit_by_fsr)
            data = [[final_score]]
            row = pd.DataFrame(data, columns=['Anomaly-Hit'])
            
            if cumulative_score_df is None:
                cumulative_score_df = row
            else:
                cumulative_score_df = cumulative_score_df.append(row)
            
            end = time.time()
            print("The time of execution of above program is :", end-start)
         
        return cumulative_score_df        

    def scan_stream_idle(self, data_frame):
        number_of_rows = data_frame.shape[0]
        fifo_length = 2000
        score_df = None
        count = 0
        all_keys = list(data_frame.columns)
        fsr_keys = list(filter(self.is_fsr_key, all_keys))
        
        for fifo_index in range(0, number_of_rows-fifo_length, 10):
            start = time.time()
            print('index: ' + str(fifo_index))
            fifo_frame = data_frame.iloc[fifo_index:fifo_index+fifo_length]
            filtered_fsr_keys = self.__get_sanity_keys(fifo_frame.iloc[int(fifo_frame.shape[0]/2) + int(fifo_frame.shape[0]/4):], fsr_keys)
            fsr_keys = filtered_fsr_keys # Optimization: Don't check deleted keys again.
            min_score = 1
            for fsr_key in filtered_fsr_keys:
                outlierFrame = fifo_frame[fsr_key].rolling(window=200).mean().dropna()
                pct_frame = outlierFrame.pct_change(periods=200)
                # current_score = score_activity_idle_via_pct(pct_frame)
                current_score = self.__score_activity_idle_via_MW(outlierFrame)
                min_score = min(current_score, min_score)
            data = [[min_score]]
            row = pd.DataFrame(data, columns=['Activity-Idle'])
            
            if score_df is None:
                score_df = row
            else:
                score_df = score_df.append(row)
            
            end = time.time()
            print("The time of execution of above program is :", end-start)
        
        return score_df

    def scan_stream_activity_walk(self, data_frame):
        number_of_rows = data_frame.shape[0]
        fifo_length = 2000
        score_df = None
        count = 0
        all_keys = list(data_frame.columns)
        fsr_keys = list(filter(self.is_fsr_key, all_keys))
        
        for fifo_index in range(0, number_of_rows-fifo_length, 1):
            start = time.time()
            print('index: ' + str(fifo_index))
            fifo_frame = data_frame.iloc[fifo_index:fifo_index+fifo_length]
            filtered_fsr_keys = self.__get_sanity_keys(fifo_frame.iloc[int(fifo_frame.shape[0]/2) + int(fifo_frame.shape[0]/4):], fsr_keys)
        
            fsr_keys = filtered_fsr_keys # Optimization: Don't check deleted keys again.
            seas_decom_prob_walk_by_fsr = dict(zip(filtered_fsr_keys, zip(len(filtered_fsr_keys) * [0])))
            frame_agreement_score = 0
            frame_decompose_score = 0
            for fsr_key in filtered_fsr_keys:
                nonoutlier_frame = fifo_frame[[fsr_key]]
                # A more aggresive filter for smoother signal recognition, 1/4 second smooth.
                nonoutlier_frame = nonoutlier_frame.rolling(window=200).mean().dropna()            
                fft_frame = self.__convert_to_fft_signal(nonoutlier_frame)
                frame_agreement_score += self.__score_frame_walk(fft_frame[[fsr_key]])
                seas_decom_prob_walk_by_fsr[fsr_key] = self.__score_seasonal_decomposition(nonoutlier_frame[[fsr_key]])
        
            # Final Score for all.
            frame_score = self.__probability_of_step(frame_agreement_score, seas_decom_prob_walk_by_fsr)
            data = [[frame_score]]
            row = pd.DataFrame(data, columns=['Activity-Walk'])
            
            if score_df is None:
                score_df = row
            else:
                score_df = score_df.append(row)
            
            end = time.time()
            print("The time of execution of above program is :", end-start)

        return score_df

    # Helpers

    def __score_activity_idle_via_pct(self, pct_frame):
        x = np.arange(0, 1, 0.001)
        y = expon.cdf(x, 0, 0.00001)
        y = 1-y
        epsilon = 0.01
        subframe_min = abs(pct_frame.min())
        subframe_max = pct_frame.max()
        subframe_max_change = subframe_max if subframe_max > subframe_min else subframe_min
        result = np.where(np.logical_and(x >= subframe_max_change-epsilon, x <= subframe_max_change+epsilon))
        if len(result[0]) == 0:
            return 0
        distribution_index = result[0][0]
        return y[distribution_index]

    def __score_activity_idle_via_MW(self, fifo_frame):
        number_of_rows = fifo_frame.shape[0]
        inner_window_length = 10
        x = np.arange(0, 100, 0.01)
        y = expon.cdf(x, 0, 50)
        epsilon = 1
        min_frame_score = 1

        for i in range(0, number_of_rows-inner_window_length, inner_window_length):
            window_frame = fifo_frame.iloc[i:i+inner_window_length]        
            window_mean = window_frame.mean()
            dist_max = int(fifo_frame.max() - window_mean)
            dist_min = int(window_mean - fifo_frame.min())
            dist_greatest = dist_max if dist_max > dist_min else dist_min

            if dist_greatest >= 100:
                min_frame_score = 0
            result = np.where(np.logical_and(x >= dist_greatest-epsilon, x <= dist_greatest+epsilon))
            if len(result[0])==0:
                continue
            distribution_index = result[0][0]
            min_frame_score = min(min_frame_score, y[distribution_index])
        
        return min_frame_score

    def __probability_of_step(self, count_agreement, decompose_score_by_fsr):
        count_total = len(decompose_score_by_fsr)
        probability_fsr_agreement = 0.5
        probability_ARMA = 1 - probability_fsr_agreement

        # Compute Total Decompose Score
        decompose_total_percent = probability_ARMA * 100 # 0.5 * 100 = 50%
        decompose_percent_per_fsr = decompose_total_percent / count_total
        decompose_percent_sum = 0
        for value in decompose_score_by_fsr.values():
            decompose_percent_sum += decompose_percent_per_fsr * value

        return probability_fsr_agreement * (count_agreement / count_total) + decompose_percent_sum/100

    def __score_frame_walk(self, data_frame):
        is_step_validated = self.validate_complete_step(data_frame)
        if is_step_validated:
            return 1
        return 0

    def __validate_complete_step(self, data_frame):
        data_frame.columns = [column.replace("-", "_") for column in data_frame.columns]
        key = data_frame.columns[0]
        number_of_rows = data_frame.shape[0]
        left_hf = data_frame.iloc[:int(number_of_rows/2)]
        right_hf = data_frame.iloc[int(number_of_rows/2):]

        left_min_idx = (left_hf.idxmin())[0]
        left_max_idx = (left_hf.idxmax())[0]

        right_min_idx = (right_hf.idxmin())[0]
        right_max_idx = (right_hf.idxmax())[0]

        max_min_distance_limit = 50

        # print('zero' + str(left_min_idx) + '|' + str(left_max_idx) + '|' + str(right_min_idx) + '|' +  str(right_max_idx))
        if left_max_idx < left_min_idx and right_max_idx < right_min_idx:
            left_distance = left_min_idx - left_max_idx
            right_distance = right_min_idx - right_max_idx
            # print('first')
            if left_distance > max_min_distance_limit and right_distance > max_min_distance_limit:
                # Optional check-up
                left_diff_frame = data_frame.iloc[left_max_idx:left_min_idx].diff().dropna()
                right_diff_frame = data_frame.iloc[right_max_idx:right_min_idx].diff().dropna()
                mid_diff_frame = data_frame.iloc[left_min_idx:right_max_idx].diff().dropna()
                # Validate all values are decaying... if shape < m, a parameter for small deviation.
                # print('second')            
                if left_diff_frame.query(key + ' > 0').shape[0] == 0 and right_diff_frame.query(key + ' > 0').shape[0] == 0 and mid_diff_frame.query(key + ' < 0').shape[0] == 0:
                    # print('third')
                    # Verify edges as peaks and not just max
                    is_left_max_peak = left_max_idx - data_frame.index[0] > 0
                    is_right_min_peak = data_frame.index[-1] - right_min_idx > 0
                    if is_left_max_peak and is_right_min_peak:
                        return True

        return False

    def __convert_to_fft_signal(self, data_frame):
        key = data_frame.columns[0]
        f = data_frame[key].astype(np.float32).to_numpy()
        # print(f)
        dt = 1/data_frame.shape[0] # 1/data_frame.shape[0]
        t = np.arange(0, 1, dt)

        n = len(t)
        fhat = np.fft.fft(f, n)
        PSD = fhat * np.conj(fhat) / n # Power Spectral Density
        freq = (1/(dt*n)) * np.arange(n)
        L = np.arange(1, np.floor(n/2), dtype='int')

        indices = PSD > 100
        PSDClean = PSD * indices
        fhat = indices * fhat
        ffilt = np.fft.ifft(fhat)
        result = pd.DataFrame(ffilt, columns=[key])
        result[key] = result[key].apply(lambda x: round(x.real))
        return result

    def __score_seasonal_decomposition(self, data):
        column_key = data.columns[0]
        result_mul = self.seasonal_decompose(data, model='multiplicative', freq=500)
        # Actual Values = Product of (Seasonal * Trend * Resid)
        df_reconstructed = pd.concat([result_mul.seasonal, result_mul.trend, result_mul.resid, result_mul.observed], axis=1)
        df_reconstructed.columns = ['seas', 'trend', 'resid', 'actual_values']
        df_reconstructed = df_reconstructed.dropna()

        return float(self.is_walk_residual_multiplicative(df_reconstructed['resid'])) * 0.5 + float(self.is_walk_trend_multiplicative(df_reconstructed[['trend']])) * 0.5
        
    def __is_walk_residual_multiplicative(self, data_resid):
        number_of_rows = data_resid.shape[0]
        window_length = 10
        for i in range(0, number_of_rows-window_length, 10):
            fifo_frame = data_resid.iloc[i:i+window_length]
            frame_min = fifo_frame.min()
            frame_max = fifo_frame.max()
            frame_mean = fifo_frame.mean()
            if not(frame_mean < 1.01 and frame_mean >= 0.98 and frame_min > 0.98 and frame_max < 1.05):
                return False
        return True

    def __is_walk_trend_multiplicative(self, data_trend):
        key = data_trend.columns[0]
        frame_min_index = (data_trend.idxmin())[0]
        frame_max_index = (data_trend.idxmax())[0]
        is_left_min_peak = frame_max_index - data_trend.index[0] > 0
        is_right_max_peak = data_trend.index[-1] - frame_min_index > 0

        if frame_min_index < frame_max_index and is_left_min_peak and is_right_max_peak:
            left_diff_frame = data_trend.iloc[0:frame_min_index].diff().apply(lambda x: round(x)).dropna()
            right_diff_frame = data_trend.iloc[frame_max_index:data_trend.index[-1]].diff().apply(lambda x: round(x)).dropna()
            mid_diff_frame = data_trend.iloc[frame_min_index:frame_max_index].diff().apply(lambda x: round(x)).dropna()

            if left_diff_frame.query(key + ' > 0').shape[0] == 0 and right_diff_frame.query(key + ' > 0').shape[0] == 0 and mid_diff_frame.query(key + ' < 0').shape[0] == 0:
                return True
        return False

    # %% Let's generate an arbitrary formula to satisfy a hit prediction.
    def __score_fsrs(self, fsrs_dict):
        ordered_keys = fsrs_dict.keys()
        splits_count = len(ordered_keys)

        if splits_count == 0:
            return 0
        elif splits_count == 1:
            key = list(fsrs_dict.keys())[0]
            return fsrs_dict[key]
        elif splits_count == 2:
            keys = list(fsrs_dict.keys())
            return 0.5*fsrs_dict[keys[0]] + 0.5*fsrs_dict[keys[1]]
        # More than 2 fsrs are active..
        probability_factor = []
        factor = 100
        for i in range(0, splits_count):
            factor /= 2
            probability_factor.append(factor)
        probability_carry = (100-sum(probability_factor))/splits_count
        probability_factor = list(map(lambda x: x + probability_carry, probability_factor))

        factors_index = 0
        result_sum = 0
        for key in ordered_keys:
            result_sum += fsrs_dict[key] * probability_factor[factors_index]
            factors_index += 1
        print(result_sum)
        return result_sum

    def __is_fsr_key(self, key):
        return str.__contains__(key, 'fsr')

    def __convert_to_voltage(self, data_frame, resistance):
        input_voltage = 3.3
        teensy_res_bit = math.pow(2, 12)
        voltage_frame = data_frame.copy()
        
        voltage_frame = voltage_frame.apply(lambda x: (x * (input_voltage/teensy_res_bit)/resistance))
        return voltage_frame

    def __grubbs_stat(self, y):
        std_dev = np.std(y)
        avg_y = np.mean(y)
        abs_val_minus_avg = abs(y - avg_y)
        max_of_deviations = max(abs_val_minus_avg)
        max_ind = np.argmax(abs_val_minus_avg)
        Gcal = max_of_deviations/ std_dev
        # print("Grubbs Statistics Value : {}".format(Gcal))
        return Gcal, max_ind

    def __calculate_critical_value(self, size, alpha):
        t_dist = stats.t.ppf(1 - alpha / (2 * size), size - 2)
        numerator = (size - 1) * np.sqrt(np.square(t_dist))
        denominator = np.sqrt(size) * np.sqrt(size - 2 + np.square(t_dist))
        critical_value = numerator / denominator
        # print("Grubbs Critical Value: {}".format(critical_value))
        return critical_value

    def __check_G_values(self, Gs, Gc, inp, max_index):
        if Gs > Gc:
            # print('{} is an outlier. G > G-critical: {:.4f} > {:.4f} \n'.format(inp[max_index], Gs, Gc))
            return True
        else:
            # print('{} is not an outlier. G > G-critical: {:.4f} > {:.4f} \n'.format(inp[max_index], Gs, Gc))
            return False

    def __ESD_Test(self, input_series, alpha, max_outliers):
        index_set = set()
        for iterations in range(max_outliers):
            Gcritical = self.calculate_critical_value(len(input_series), alpha)
            Gstat, max_index = self.grubbs_stat(input_series)
            should_remove = self.check_G_values(Gstat, Gcritical, input_series, max_index)
            # print('check - ')
            if should_remove:
                index_set.add(max_index)            
                # print('Removed.')
        
        return index_set

    def __scan_grubb_outliers(self, data_frame):
        number_of_rows = data_frame.shape[0]
        inner_window_length = 15# int(number_of_row-1)
        index_set = set()
        count_outliers = 0
        nonOutlier_data = data_frame.copy()
        # Find all grubs outliers.
        for i in range(0, number_of_rows-inner_window_length, inner_window_length):
            if i+inner_window_length >= number_of_rows-inner_window_length-count_outliers:
                break
            outlier_indexes = self.__ESD_Test(data_frame.iloc[i:i+inner_window_length], 0.05, 1)
            shifted_outlier_indexes = set()
            for index in outlier_indexes:
                newValue = index + i
                shifted_outlier_indexes.add(newValue)
            index_set.update(shifted_outlier_indexes)
            count_outliers = len(index_set)
        
        for index in index_set:
            nonOutlier_data.iloc[index] = math.nan

        nonOutlier_data = nonOutlier_data.dropna()

        return nonOutlier_data

    def __score_frame(self, data_frame):
        x = np.arange(0, 1, 0.0001)
        y = expon.cdf(x, 0, 0.3)
        epsilon = 0.01
        inner_window_frame = 10
        pct_df = data_frame.pct_change(periods=200).dropna()
        number_of_rows = pct_df.shape[0]
        min_tuple = [0, 0]

        for index in range(0, number_of_rows-inner_window_frame, inner_window_frame):
            subframe = pct_df.iloc[index:index+inner_window_frame]
            subframe_min = abs(subframe.min())
            result = np.where(np.logical_and(x >= subframe_min-epsilon, x <= subframe_min+epsilon))
            if len(result[0])==0:
                continue
            distribution_index = result[0][0]

            if min_tuple[0] < subframe_min:
                min_tuple[0] = subframe_min
                min_tuple[1] = y[distribution_index]

        return min_tuple[1]

    def __is_signal_noise(self, data):
        number_of_rows = data.shape[0]
        window = 100
        max_fsr_limit = 4095
        min_fsr_limit = 0
        former_mean = 0
        same_signal = 0
        for index in range(0, number_of_rows-window, window):
            subframe = data.iloc[index : index+window]
            mean = subframe.mean()
            if subframe.max() > max_fsr_limit or subframe.min() < min_fsr_limit or mean < 10:
                return True
            if former_mean == -1 or former_mean != mean:
                former_mean = mean
            elif former_mean == mean:
                same_signal += 1

        if same_signal > 5:
            return True

        return False

    def __is_signal_saturated(self, data):
        number_of_rows = data.shape[0]
        window = 100
        
        for index in range(0, number_of_rows-window, 1):
            subframe = data.iloc[index : index+window]
            mean = subframe.mean()
            if mean < 10:
                return True
        return False

    def __get_sanity_keys(self, data, keys):
        result = keys.copy()

        for key in keys:            
            isNoise = self.is_signal_noise(data[key]) or self.is_signal_saturated(data[key])            
            if isNoise:
                result.remove(key)
        return result
