# 我的json序列化实现

# json序列化由于已知语言序列结构，因此可以直接使用，比反序列化简单

def keyToJsonKey(Key) -> str:
    return '"' + str(Key) + '"'

def stringToJsonString(Str: str) -> str:
    return '"' + str(Str) + '"'

def numToJsonNum(Num: int | float) -> str:
    return str(Num)

def NoneToJsonNull(PyNone) -> str:
    return "null"

def boolToJsonBool(PyBool: bool) -> str:
    if PyBool is True:
        return "true"
    if PyBool is False:
        return "false"

def ListToArray(PyList: list) -> str:
    result = '['
    mark = 0
    for item in PyList:
        if mark == 0:
            mark = 1 # 第一次不接续逗号（否则造成前随逗号）
        else:
            result += ', ' # 接续逗号
        if item is None:
            result += NoneToJsonNull(item)
        elif isinstance(item, bool):
            result += boolToJsonBool(item)
        elif isinstance(item, int) or isinstance(item, float):
            result += numToJsonNum(item)
        elif isinstance(item, str):
            result += stringToJsonString(item)
        elif isinstance(item, list):
            result += ListToArray(item)
        elif isinstance(item, dict):
            result += DictToObject(item)
        else:
            raise Exception("转换失败!")
    result += ']'
    return result

def DictToObject(PyDict: dict) -> str:
    result = '{'
    mark = 0
    for (key, value) in PyDict.items():
        if mark == 0:
            mark = 1 # 第一次不接续逗号（否则造成前随逗号）
        else:
            result += ', ' # 接续逗号
        result += keyToJsonKey(key)
        result += ': '
        if value is None:
            result += NoneToJsonNull(value)
        elif isinstance(value, bool):
            result += boolToJsonBool(value)
        elif isinstance(value, int) or isinstance(value, float):
            result += numToJsonNum(value)
        elif isinstance(value, str):
            result += stringToJsonString(value)
        elif isinstance(value, list):
            result += ListToArray(value)
        elif isinstance(value, dict):
            result += DictToObject(value)
        else:
            raise Exception("转换失败!")
    result += '}'
    return result
        

def Start(DealDict: dict) -> str:
    return DictToObject(DealDict)
    
