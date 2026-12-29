import ctypes

backend = ctypes.CDLL("./banking_backend.dll")

print("C++ backend loaded successfully!")