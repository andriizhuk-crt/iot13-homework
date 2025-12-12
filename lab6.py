import logging
from functools import wraps

class FileNotFound(Exception):
    """File not found."""
    pass

class FileCorrupted(Exception):
    """The file is corrupted or unreadable."""
    pass

def logged(exception, mode="console"):
    """
    Logs errors to the console or to a file when the specified occurs exception.
    mode = "console" or "file"
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            logger = logging.getLogger(func.__name__)
            logger.setLevel(logging.ERROR)
            if mode == "file":
                handler = logging.FileHandler("log.txt", encoding="utf-8")
            else:
                handler = logging.StreamHandler()

            logger.addHandler(handler)

            try:
                return func(*args, **kwargs)
            except exception as e:
                logger.error(f"Помилка в {func.__name__}: {str(e)}")
                raise
            finally:
                logger.removeHandler(handler)

        return wrapper
    return decorator

class FileManager:

    def __init__(self, filepath):
        self.filepath = filepath
        try:
            open(self.filepath, "r").close()
        except FileNotFoundError:
            raise FileNotFound("File not found!")
    @logged(FileCorrupted, mode="console")
    def read(self):
        try:
            with open(self.filepath, "r", encoding="utf-8") as f:
                return f.read()
        except Exception:
            raise FileCorrupted("Error reading file!")

    @logged(FileCorrupted, mode="file")
    def write(self, text):
        try:
            with open(self.filepath, "w", encoding="utf-8") as f:
                f.write(text)
        except Exception:
            raise FileCorrupted("Error writing to file!")

    @logged(FileCorrupted, mode="file")
    def append(self, text):
        try:
            with open(self.filepath, "a", encoding="utf-8") as f:
                f.write(text)
        except Exception:
            raise FileCorrupted("Failed to add to file!")

    def sort_and_count(self, text):
        ukr_alphabet = [
            "а", "б", "в", "г", "ґ", "д", "е", "є", "ж", "з", "и", "і", "ї", "й",
            "к", "л", "м", "н", "о", "п", "р", "с", "т", "у", "ф", "х", "ц", "ч",
            "ш", "щ", "ь", "ю", "я"
        ]

        order = {ch: i for i, ch in enumerate(ukr_alphabet)}
        def sort_key(c):
            return order.get(c.lower(), len(order))
        sorted_chars = sorted(text, key=sort_key)
        sorted_text = "".join(sorted_chars)
        char_stats = {}
        for ch in sorted_chars:
            char_stats[ch] = char_stats.get(ch, 0) + 1
        self.write(sorted_text)
        return sorted_text, char_stats
fm = FileManager("test.txt")
new_word = input("Enter a word: ")
fm.append(new_word)
all_text = fm.read()
words = all_text.split()
sorted_text, stats = fm.sort_and_count(all_text)
for w in words:
    print(w)
print(sorted_text)
print(stats)


