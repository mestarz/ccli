import time
import functools

def retry(tries=3, delay=1):
    """
    A simple retry decorator.

    :param tries: The maximum number of times to retry.
    :param delay: The delay between retries in seconds.
    """
    def deco_retry(func):
        @functools.wraps(func)
        def f_retry(*args, **kwargs):
            mtries, mdelay = tries, delay
            while mtries > 1:
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    # In a real app, you would log this error.
                    # For now, we can just print a warning.
                    print(f"Warning: {func.__name__} failed with {e}, retrying in {mdelay}s...")
                    time.sleep(mdelay)
                    mtries -= 1
            return func(*args, **kwargs)
        return f_retry
    return deco_retry
