# json串解析（反序列化）的递归下降parser（搭配语法制导翻译）实现，我们介绍三种实现模式
# 第一种实现模式：对左递归消除后文法进行分析，给出S属性的语法制导翻译方案的模式
# 第二种实现模式：直接进行教科书式的左递归消除的L属性语法制导翻译方案的模式
# 第三种实现模式：对第二种实现模式进行尾递归优化的模式
# 注：为什么初始文法要写成左递归模式？因为如果不写成左递归，就会有公共左公因子，这个仍需要额外处理，且还没有左递归消除那么直观高效。



# 先介绍原始文法及语法制导定义：
# S -> Object {S.s = Object.s}
# Object -> { KeyValues } {Object.s = dict(KeyValues.s)}
# KeyValues -> NeKeyValues {KeyValues.s = NeKeyValues.s}
#            | epsilon {KeyValues.s = []}
# NeKeyValues:1 -> NeKeyValues:2 , KeyValue { NeKeyValues:1.s = NeKeyValues:2.s + [KeyValue.s]}
#              | KeyValue {NeKeyValues.s = [KeyValue.s]}
# KeyValue -> Key : Value {KeyValue.s = (Key.s, Value.s)}
# Key -> StringOrKey {Key.s = StringOrKey.value}
# Value -> String {Value.s = String.s}
#        | Object {Value.s = Object.s}
#        | Array {Value.s = Array.s}
#        | number {Value.s = number.value}
#        | Boolean {Value.s = Boolean.s}
#        | null {Value.s = None}
# String -> StringOrKey {String.s = StringOrKey.value}
# Boolean -> true {Boolean.s = True}
#          | false {Boolean.s = False}
# Array -> [ Values ] {Array.s = Values.s}
# Values -> NeValues {Values.s = NeValues.s} 
#         | epsilon {Values.s = []}
# NeValues:1 -> NeValues:2 , Value { NeValues:1.s = NeValues:2.s + [Value.s]}
#             | Value {NeValues.s = [Value.s]}

# 上述文法无左公因子，但是NeKeyValues和NeValues含左递归，我们进行左递归消除和相应语法制导翻译方案的改写

# 先介绍方案一: 按照消除左递归模式改写基础文法，然后可以相应为其制作S属性语法制导定义（非教科书式的，但依旧是正确而合理的实现手段）
# 对NeKeyValues:
# NeKeyValues -> KeyValue RestKeyValues {NeKeyValues.s = [KeyValue.s] + RestKeyValues.s (头插法)}
# RestKeyValues:1 -> , KeyValue RestKeyValues:2 {RestKeyValues:1.s = [KeyValue.s] + RestKeyValues:2.s (头插法)}
#                  | epsilon {RestKeyValues.s = []}

# 对NeValues:
# NeValues -> Value RestValues {NeValue.s = [Value.s] + RestValues.s (头插法)}
# RestValues:1 -> , Value RestValues:2 {RestValues:1.s = [Value.s] + RestValues:2.s (头插法)}
#               | epsilon {RestValues.s = []}

# 改写后，该文法为LL(1)的
# 一共有 StringOrKey, true, false, null, ':', ',', '[', ']', '{', '}', number 这些终结符
# 一共有 S, Object, KeyValues, NeKeyValues, KeyValue, RestKeyValues, Key, Value,
# String, Array, Boolean, Values, NeValues, RestValues 这些非终结符

# 我们求出各非终结符的FIRST集如下:
# FIRST(S) = { '{' }
# FIRST(KeyValues) = FIRST(NeKeyValues) + {epsilon} = {StringOrKey, epsilon}
# FIRST(NeKeyValues) = FIRST(KeyValue) = FIRST(Key) = {StringOrKey}
# FIRST(Value) = FIRST(String) + FIRST(Object) + FIRST(Array) + FIRST(Boolean) + {number, null}
# = {StringOrKey, '{', '[', true, false, number, null}
# FIRST(String) = {StringOrKey}
# FIRST(Object) = {'{'}
# FIRST(Array) = {'['}
# FIRST(Boolean) = {true, false}
# FIRST(Values) = FIRST(NeValues) + {epsilon} 
# = {StringOrKey, '{', '[', true, false, number, null, epsilon}
# FIRST(NeValues) = FIRST(Value) = {StringOrKey, '{', '[', true, false, number, null}
# FIRST(RestKeyValues) = {',', epsilon}
# FIRST(RestValues) = {',', epsilon}

# 在LL(1)制作预测分析表时，只需要关注FIRST集合中包含epsilon的非终结符的FOLLOW集
# 因此只需要求 KeyValues, Values, RestKeyValues, RestValues 的FOLLOW集合

# 它们的FOLLOW集如下:
# FOLLOW(S) = { $ }
# FOLLOW(KeyValues) = { '}' }
# FOLLOW(Values) = { ']' }
# FOLLOW(RestKeyValues) = FOLLOW(NeKeyValues) = FOLLOW(KeyValues) = { '}' }
# FOLLOW(RestValues) = FOLLOW(NeValues) = FOLLOW(Values) = { ']' }





# 由上分析可制作LL(1)预测分析表（见附表ParserTable.md）

from tokenizer import Tokenizer

class Parser:
    def __init__(self, text: str):
        self.tokenizer = Tokenizer(text)
        self.lookahead = self.tokenizer.get_next_token() # 第一个token（一开始的lookahead）
    
    # 辅助函数Match，Match自带前进，Match不抛错就代表成功（Match成功会带回被Match的lookahead_value)
    def Match(self, token_type: str):
        match_result = False
        if self.lookahead is None:
            match_result = False
        elif self.lookahead.type == token_type:
            match_result = True
        else:
            match_result = False
            
        if not match_result:
            raise Exception("json解析过程中出现语法错误!")
        
        # 记录并带回被match的token的value
        match_value = self.lookahead.value
        # lookahead前进一步
        self.lookahead = self.tokenizer.get_next_token()
        return match_value
    
    # S，开始非终结符
    def S(self):
        if self.lookahead is None:
            # 说明输入串已经读完，根据预测分析表，应当报错
            raise Exception("json解析过程中出现语法错误!")
        # 接着继续根据预测分析表选择产生式，并附带上语法制导翻译的语义动作（进行语法制导翻译）
        if self.lookahead.type == "{":
            # 应用 S -> Object {S.s = Object.s}
            Object_s = self.Object()
            S_s = Object_s
            return S_s
        else:
            # 根据预测分析表，应报错
            raise Exception("json解析过程中出现语法错误!")
    
    # Object 非终结符
    def Object(self):
        if self.lookahead is None:
            # 说明输入串已经读完，根据预测分析表，应当报错
            raise Exception("json解析过程中出现语法错误!")
        # 接着继续根据预测分析表选择产生式，并附带上语法制导翻译的语义动作（进行语法制导翻译）
        if self.lookahead.type == "{":
            # 应用 Object -> { KeyValues } {Object.s = dict(KeyValues.s)}
            self.Match("{")
            KeyValues_s = self.KeyValues()
            self.Match("}")
            # 应用S属性SDT语义动作
            Object_s = dict(KeyValues_s)
            return Object_s
        else:
            # 根据预测分析表，应报错
            raise Exception("json解析过程中出现语法错误!")
    
    # KeyValues 非终结符
    def KeyValues(self):
        if self.lookahead is None:
            # 说明输入串已经读完，根据预测分析表，应当报错
            raise Exception("json解析过程中出现语法错误!")
        # 接着继续根据预测分析表选择产生式，并附带上语法制导翻译的语义动作（进行语法制导翻译）
        if self.lookahead.type == "StringOrKey":
            # 应用 KeyValues -> NeKeyValues {KeyValues.s = NeKeyValues.s}
            NeKeyValues_s = self.NeKeyValues()
            KeyValues_s = NeKeyValues_s
            return KeyValues_s
        elif self.lookahead.type == "}":
            # 应用 KeyValues -> epsilon {KeyValues.s = []}
            KeyValues_s = []
            return KeyValues_s
        else:
            # 根据预测分析表，应报错
            raise Exception("json解析过程中出现语法错误!")
    
    # NeKeyValues 非终结符
    def NeKeyValues(self):
        if self.lookahead is None:
            # 说明输入串已经读完，根据预测分析表，应当报错
            raise Exception("json解析过程中出现语法错误!")
        # 接着继续根据预测分析表选择产生式，并附带上语法制导翻译的语义动作（进行语法制导翻译）
        if self.lookahead.type == "StringOrKey":
            # 应用 NeKeyValues -> KeyValue RestKeyValues {NeKeyValues.s = [KeyValue.s] + RestKeyValues.s (头插法)}
            KeyValue_s = self.KeyValue()
            RestKeyValues_s = self.RestKeyValues()
            NeKeyValues_s = [KeyValue_s] + RestKeyValues_s
            return NeKeyValues_s
        else:
            # 根据预测分析表，应报错
            raise Exception("json解析过程中出现语法错误!")   
    
    # KeyValue 非终结符
    def KeyValue(self):
        if self.lookahead is None:
            # 说明输入串已经读完，根据预测分析表，应当报错
            raise Exception("json解析过程中出现语法错误!")
        # 接着继续根据预测分析表选择产生式，并附带上语法制导翻译的语义动作（进行语法制导翻译）
        if self.lookahead.type == "StringOrKey":
            # 应用 KeyValue -> Key : Value {KeyValue.s = (Key.s, Value.s)}
            Key_s = self.Key()
            self.Match(":")
            Value_s = self.Value()
            KeyValue_s = (Key_s, Value_s)
            return KeyValue_s
        else:
            # 根据预测分析表，应报错
            raise Exception("json解析过程中出现语法错误!")
    
    # RestKeyValues 非终结符
    def RestKeyValues(self):
        if self.lookahead is None:
            # 说明输入串已经读完，根据预测分析表，应当报错
            raise Exception("json解析过程中出现语法错误!")
        # 接着继续根据预测分析表选择产生式，并附带上语法制导翻译的语义动作（进行语法制导翻译）
        if self.lookahead.type == ",":
            # 应用 RestKeyValues:1 -> , KeyValue RestKeyValues:2 {RestKeyValues:1.s = [KeyValue.s] + RestKeyValues:2.s (头插法)}
            self.Match(",")
            KeyValue_s = self.KeyValue()
            RestKeyValues_2_s = self.RestKeyValues()
            RestKeyValues_1_s = [KeyValue_s] + RestKeyValues_2_s
            return RestKeyValues_1_s
        elif self.lookahead.type == "}":
            # 应用 RestKeyValues -> epsilon {RestKeyValues.s = []}
            RestKeyValues_s = []
            return RestKeyValues_s
        else:
            # 根据预测分析表，应报错
            raise Exception("json解析过程中出现语法错误!")
        
    # Key 非终结符
    def Key(self):
        if self.lookahead is None:
            # 说明输入串已经读完，根据预测分析表，应当报错
            raise Exception("json解析过程中出现语法错误!")
        # 接着继续根据预测分析表选择产生式，并附带上语法制导翻译的语义动作（进行语法制导翻译）
        if self.lookahead.type == "StringOrKey":
            # 应用 Key -> StringOrKey {Key.s = StringOrKey.value}
            StringOrKey_value = self.Match("StringOrKey")
            Key_s = StringOrKey_value
            return Key_s
        else:
            # 根据预测分析表，应报错
            raise Exception("json解析过程中出现语法错误!")
    
    # Value 非终结符
    def Value(self):
        if self.lookahead is None:
            # 说明输入串已经读完，根据预测分析表，应当报错
            raise Exception("json解析过程中出现语法错误!")
        # 接着继续根据预测分析表选择产生式，并附带上语法制导翻译的语义动作（进行语法制导翻译）
        if self.lookahead.type == "StringOrKey":
            # 应用 Value -> String {Value.s = String.s}
            String_s = self.String()
            Value_s = String_s
            return Value_s
        elif self.lookahead.type == "true":
            # 应用 Value -> Boolean {Value.s = Boolean.s}
            Boolean_s = self.Boolean()
            Value_s = Boolean_s
            return Value_s
        elif self.lookahead.type == "false":
            # 应用 Value -> Boolean {Value.s = Boolean.s}
            Boolean_s = self.Boolean()
            Value_s = Boolean_s
            return Value_s
        elif self.lookahead.type == "null":
            # 应用 Value -> null {Value.s = None}
            self.Match("null")
            Value_s = None
            return Value_s
        elif self.lookahead.type == "[":
            # 应用 Value -> Array {Value.s = Array.s}
            Array_s = self.Array()
            Value_s = Array_s
            return Value_s
        elif self.lookahead.type == "{":
            # 应用 Value -> Object {Value.s = Object.s}
            Object_s = self.Object()
            Value_s = Object_s
            return Value_s
        elif self.lookahead.type == "number":
            # 应用 Value -> number {Value.s = number.value}
            number_value = self.Match("number")
            Value_s = number_value
            return Value_s
        else:
            # 根据预测分析表，应报错
            raise Exception("json解析过程中出现语法错误!")
    
    # String 非终结符
    def String(self):
        if self.lookahead is None:
            # 说明输入串已经读完，根据预测分析表，应当报错
            raise Exception("json解析过程中出现语法错误!")
        # 接着继续根据预测分析表选择产生式，并附带上语法制导翻译的语义动作（进行语法制导翻译）
        if self.lookahead.type == "StringOrKey":
            # 应用 String -> StringOrKey {String.s = StringOrKey.value}
            StringOrKey_value = self.Match("StringOrKey")
            String_s = StringOrKey_value
            return String_s
        else:
            # 根据预测分析表，应报错
            raise Exception("json解析过程中出现语法错误!")
        
    # Array 非终结符
    def Array(self):
        if self.lookahead is None:
            # 说明输入串已经读完，根据预测分析表，应当报错
            raise Exception("json解析过程中出现语法错误!")
        # 接着继续根据预测分析表选择产生式，并附带上语法制导翻译的语义动作（进行语法制导翻译）
        if self.lookahead.type == "[":
            # 应用 Array -> [ Values ] {Array.s = Values.s}
            self.Match("[")
            Values_s = self.Values()
            self.Match("]")
            Array_s = Values_s
            return Array_s
        else:
            # 根据预测分析表，应报错
            raise Exception("json解析过程中出现语法错误!")

    # Boolean 非终结符
    def Boolean(self):
        if self.lookahead is None:
            # 说明输入串已经读完，根据预测分析表，应当报错
            raise Exception("json解析过程中出现语法错误!")
        # 接着继续根据预测分析表选择产生式，并附带上语法制导翻译的语义动作（进行语法制导翻译）
        if self.lookahead.type == "true":
            # 应用 Boolean -> true {Boolean.s = True}
            self.Match("true")
            Boolean_s = True
            return Boolean_s
        elif self.lookahead.type == "false":
            # 应用 Boolean -> false {Boolean.s = False}
            self.Match("false")
            Boolean_s = False
            return Boolean_s
        else:
            # 根据预测分析表，应报错
            raise Exception("json解析过程中出现语法错误!")

    # Values 非终结符
    def Values(self):
        if self.lookahead is None:
            # 说明输入串已经读完，根据预测分析表，应当报错
            raise Exception("json解析过程中出现语法错误!")
        # 接着继续根据预测分析表选择产生式，并附带上语法制导翻译的语义动作（进行语法制导翻译）
        if  (
            self.lookahead.type == "StringOrKey" 
            or self.lookahead.type == "true"
            or self.lookahead.type == "false"
            or self.lookahead.type == "null"
            or self.lookahead.type == "["
            or self.lookahead.type == "{"
            or self.lookahead.type == "number"
            ):
            # 应用 Values -> NeValues {Values.s = NeValues.s}
            NeValues_s = self.NeValues()
            Values_s = NeValues_s
            return Values_s
        elif self.lookahead.type == "]":
            # 应用 Values -> epsilon {Values.s = []}
            Values_s = []
            return Values_s
        else:
            # 根据预测分析表，应报错
            raise Exception("json解析过程中出现语法错误!")
    
    # NeValues 非终结符
    def NeValues(self):
        if self.lookahead is None:
            # 说明输入串已经读完，根据预测分析表，应当报错
            raise Exception("json解析过程中出现语法错误!")
        # 接着继续根据预测分析表选择产生式，并附带上语法制导翻译的语义动作（进行语法制导翻译）
        if  (
            self.lookahead.type == "StringOrKey" 
            or self.lookahead.type == "true"
            or self.lookahead.type == "false"
            or self.lookahead.type == "null"
            or self.lookahead.type == "["
            or self.lookahead.type == "{"
            or self.lookahead.type == "number"
            ):
            # 应用 NeValues -> Value RestValues {NeValue.s = [Value.s] + RestValues.s (头插法)}
            Value_s = self.Value()
            RestValues_s = self.RestValues()
            NeValues_s = [Value_s] + RestValues_s
            return NeValues_s
        else:
            # 根据预测分析表，应报错
            raise Exception("json解析过程中出现语法错误!")

    # RestValues 非终结符
    def RestValues(self):
        if self.lookahead is None:
            # 说明输入串已经读完，根据预测分析表，应当报错
            raise Exception("json解析过程中出现语法错误!")
        # 接着继续根据预测分析表选择产生式，并附带上语法制导翻译的语义动作（进行语法制导翻译）
        if self.lookahead.type == ",":
            # 应用 RestValues:1 -> , Value RestValues:2 {RestValues:1.s = [Value.s] + RestValues:2.s (头插法)}
            self.Match(",")
            Value_s = self.Value()
            RestValues_2_s = self.RestValues()
            RestValues_1_s = [Value_s] + RestValues_2_s
            return RestValues_1_s
        elif self.lookahead.type == "]":
            # 应用 RestValues -> epsilon {RestValues.s = []}
            RestValues_s = []
            return RestValues_s
        else:
            # 根据预测分析表，应报错
            raise Exception("json解析过程中出现语法错误!")
    
    # 解析开始
    def parse(self):
        result = self.S()
        if self.lookahead is not None:
            # 说明输入串尚未读完, 没有Match完，应当报错
            raise Exception("json解析过程中出现语法错误!")
        return result

