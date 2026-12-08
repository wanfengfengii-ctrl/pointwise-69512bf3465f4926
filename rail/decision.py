def retest_status(receipt, threshold):
    if type(threshold) is not int or not 0 <= threshold <= 65535:
        raise ValueError('invalid retest threshold')
    if receipt.peak_to_peak is None:
        return 'no_samples'
    return 'retest' if receipt.peak_to_peak >= threshold else 'pass'
