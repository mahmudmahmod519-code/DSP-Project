from collections import Counter

def simple_huffman(data):
    freq = Counter(data)

    # ترتيب القيم حسب التكرار (الأكثر يتاخد كود أقصر)
    sorted_items = sorted(freq.items(), key=lambda x: x[1], reverse=True)

    codes = {}
    code = 0

    for value, _ in sorted_items:
        codes[value] = bin(code)[2:]  # تحويل ل binary string
        code += 1

    return codes

def encode(data, codes):
  result = ""
  for v in data:
      result += codes[v]
  return result
