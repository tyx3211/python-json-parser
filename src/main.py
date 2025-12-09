from parser import Parser
import os
import json
from myJsonDump import Start

current_dir = os.path.dirname(os.path.abspath(__file__))
JSON_FILE_PATH = os.path.join(current_dir, '..', 'test.json')

with open(JSON_FILE_PATH, 'r', encoding="utf-8") as f:
    data = f.read()
    myParser = Parser(data)
    myParseDict = myParser.parse()
    GeneralParseDict = json.loads(data)
    print(myParseDict)
    print(GeneralParseDict)
    print(myParseDict == GeneralParseDict)
    
    # 顺便测试我的json序列化
    myJsonDumpResult = Start(GeneralParseDict)
    GeneralDumpResult = json.dumps(GeneralParseDict)
    print(myJsonDumpResult)
    print(GeneralDumpResult)
    print(myJsonDumpResult == GeneralDumpResult)
    