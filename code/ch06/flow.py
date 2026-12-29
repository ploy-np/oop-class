# Ch6: the order in which try / except / else / finally run.
def parse_amount(text):
    try:
        amount = int(text)
    except ValueError:
        print("  except: not a whole number")
        return None
    else:
        print("  else: parsed fine")
        return amount
    finally:
        print("  finally: always")


for text in ["500", "5OO"]:
    print(text, "->")
    print("  result:", parse_amount(text))
