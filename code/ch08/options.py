# Keyword arguments, defaults and keyword-only parameters (the * in the signature).

def connect(host, port=443, *, timeout=5.0, retries=3, verify=True):
    """Pretend to connect; describe what would happen."""
    return f"{host}:{port} timeout={timeout} retries={retries} verify={verify}"


print(connect("pokeapi.co"))                  # the common case
print(connect("localhost", 8000, timeout=1))  # change what you need
print(connect("pokeapi.co", retries=0, verify=False))

try:
    connect("pokeapi.co", 443, 1.0, 5)        # 1.0? 5?
except TypeError as e:
    print("TypeError:", e)
