# json串解析（反序列化）的tokenizer，该tokenizer是弱化版，暂时不考虑串中的转义，而且总是最先引号匹配（即没支持\")
# 这是为了让我们手画状态转换图容易，否则我们需要考虑子集构造法了
# number只支持了(-)?digit+(.digit+)? = (-[0-9]|[0-9])[0-9]*(.[0-9]+)?这种形式，更复杂不考虑了


# 辅助函数
def str_to_number(s: str) -> int | float | None:
    try:
        if '.' in s:
            return float(s)
        else:
            return int(s)
    except ValueError:
        return None  # 转换失败返回 None

# 辅助函数（脱掉字符串额外记录的"")
def get_string_value(s: str) -> str:
    return s[1:len(s)-1]

# 具体状态机怎么设计的可以见附图myTokenizer.png

class Token:
    def __init__(self, type: str, value):
        self.type = type
        self.value = value



class Tokenizer:
    def __init__(self, text: str):
        # 待解析的json字符串
        self.text:str = text
        # 已解析的字符index,-1表示还没有开始解析
        self.parsed_string_index:int = -1
        # 当前字符index
        self.current_string_index:int = -1
        # 当前最新接受状态字符,-1表示这一次获取token未达到接受状态（每次返回结果前都需要重置为-1）
        self.accept_string_index:int = -1
        # 当前接受状态标号，代表是哪个接受状态，-1代表未接受
        self.accept_state:int = -1

    
    # 辅助函数
    def get_next_char_advanced(self):
        if self.current_string_index + 1 == len(self.text):
            return None
        else:
            self.current_string_index += 1
            return self.text[self.current_string_index] 
    
    # 关键暴露函数
    def get_next_token(self) -> Token | None:
        # 先检查串是否读完，若已经读完，直接给出None结果
        if self.current_string_index == len(self.text) - 1:
            return None
        
        # 开始解析
        state = 0 # 初始状态
        NextChar = None 
        # 状态机
        while True:
            if state == 0: # 开始状态
                NextChar = self.get_next_char_advanced()
                if NextChar is None:
                    break # 已经读完，退出自动机准备善后
                
                # 状态转换
                ToDict = {'"':2, "t":4, "f":8, "n":13, ":":17, ",":18, "[":19, "]":20, "{":21, "}":22, "-":26}
                if NextChar in ToDict:
                    state = ToDict[NextChar]
                elif NextChar in [" ", "\r", "\n", "\t"]:
                    state = 1
                elif NextChar in ["0", "1", "2", "3", "4", "5", "6", "7", "8", "9"]:
                    state = 23
                else: # 落入死状态
                    state = -1
            
            elif state == 1: # "空白"接受状态
                self.accept_state = 1 # 为"空白"接受状态，更新最新接受state
                self.accept_string_index = self.current_string_index # 为接受状态，更新最新接受index
                NextChar = self.get_next_char_advanced()
                if NextChar is None:
                    break # 已经读完，退出自动机准备善后
                
                # 状态转换
                if NextChar in [" ", "\r", "\n", "\t"]:
                    state = 1
                else: # 落入死状态
                    state = -1
                    
            elif state == 2: # 非接受状态
                NextChar = self.get_next_char_advanced()
                if NextChar is None:
                    break # 已经读完，退出自动机准备善后
                
                # 状态转换
                if NextChar not in ['"', "\n", "\r"]:
                    state = 2
                elif NextChar == '"':
                    state = 3
                else: # 落入死状态
                    state = -1
                    
            elif state == 3: # "StringOrKey"接受状态
                self.accept_state = 3 # 为"StringOrKey"接受状态，更新最新接受state
                self.accept_string_index = self.current_string_index # 为接受状态，更新最新接受index，确保最长匹配
                NextChar = self.get_next_char_advanced()
                if NextChar is None:
                    break # 已经读完，退出自动机准备善后
                
                # 状态转换（没有非死状态的状态转换）
                if NextChar: # 落入死状态
                    state = -1
            
            elif state == 4: # 非接受状态
                NextChar = self.get_next_char_advanced()
                if NextChar is None:
                    break # 已经读完，退出自动机准备善后
                
                # 状态转换
                if NextChar == "r":
                    state = 5
                else: # 落入死状态
                    state = -1
                    
            elif state == 5: # 非接受状态
                NextChar = self.get_next_char_advanced()
                if NextChar is None:
                    break # 已经读完，退出自动机准备善后
                
                # 状态转换
                if NextChar == "u":
                    state = 6
                else: # 落入死状态
                    state = -1
                    
            elif state == 6: # 非接受状态
                NextChar = self.get_next_char_advanced()
                if NextChar is None:
                    break # 已经读完，退出自动机准备善后
                
                # 状态转换
                if NextChar == "e":
                    state = 7
                else: # 落入死状态
                    state = -1
                    
            elif state == 7: # "true"接受状态
                self.accept_state = 7 # 为"true"接受状态，更新最新接受state
                self.accept_string_index = self.current_string_index # 为接受状态，更新最新接受index
                NextChar = self.get_next_char_advanced() # 为统一性和强调"状态转换"而写
                if NextChar is None:
                    break # 已经读完，退出自动机准备善后
                
                # 状态转换（没有非死状态的状态转换）
                if NextChar: # 落入死状态
                    state = -1
                    
            elif state == 8: # 非接受状态
                NextChar = self.get_next_char_advanced()
                if NextChar is None:
                    break # 已经读完，退出自动机准备善后
                
                # 状态转换
                if NextChar == "a":
                    state = 9
                else: # 落入死状态
                    state = -1
                    
            elif state == 9: # 非接受状态
                NextChar = self.get_next_char_advanced()
                if NextChar is None:
                    break # 已经读完，退出自动机准备善后
                
                # 状态转换
                if NextChar == "l":
                    state = 10
                else: # 落入死状态
                    state = -1
                    
            elif state == 10: # 非接受状态
                NextChar = self.get_next_char_advanced()
                if NextChar is None:
                    break # 已经读完，退出自动机准备善后
                
                # 状态转换
                if NextChar == "s":
                    state = 11
                else: # 落入死状态
                    state = -1
                    
            elif state == 11: # 非接受状态
                NextChar = self.get_next_char_advanced()
                if NextChar is None:
                    break # 已经读完，退出自动机准备善后
                
                # 状态转换
                if NextChar == "e":
                    state = 12
                else: # 落入死状态
                    state = -1
                    
            elif state == 12: # "false"接受状态
                self.accept_state = 12 # 为"false"接受状态，更新最新接受state
                self.accept_string_index = self.current_string_index # 为接受状态，更新最新接受index
                NextChar = self.get_next_char_advanced()
                if NextChar is None:
                    break # 已经读完，退出自动机准备善后
                
                # 状态转换（没有非死状态的状态转换）
                if NextChar: # 落入死状态
                    state = -1
                    
            elif state == 13: # 非接受状态
                NextChar = self.get_next_char_advanced()
                if NextChar is None:
                    break # 已经读完，退出自动机准备善后
                
                # 状态转换
                if NextChar == "u":
                    state = 14
                else: # 落入死状态
                    state = -1
                    
            elif state == 14: # 非接受状态
                NextChar = self.get_next_char_advanced()
                if NextChar is None:
                    break # 已经读完，退出自动机准备善后
                
                # 状态转换
                if NextChar == "l":
                    state = 15
                else: # 落入死状态
                    state = -1
                    
            elif state == 15: # 非接受状态
                NextChar = self.get_next_char_advanced()
                if NextChar is None:
                    break # 已经读完，退出自动机准备善后
                
                # 状态转换
                if NextChar == "l":
                    state = 16
                else: # 落入死状态
                    state = -1
                    
            elif state == 16: # "null"接受状态
                self.accept_state = 16 # 为"null"接受状态，更新最新接受state
                self.accept_string_index = self.current_string_index # 为接受状态，更新最新接受index
                NextChar = self.get_next_char_advanced()
                if NextChar is None:
                    break # 已经读完，退出自动机准备善后
                
                # 状态转换（没有非死状态的状态转换）
                if NextChar: # 落入死状态
                    state = -1
                    
            elif state == 17: # ":"接受状态
                self.accept_state = 17 # 为":"接受状态，更新最新接受state
                self.accept_string_index = self.current_string_index # 为接受状态，更新最新接受index
                NextChar = self.get_next_char_advanced()
                if NextChar is None:
                    break # 已经读完，退出自动机准备善后
                
                # 状态转换（没有非死状态的状态转换）
                if NextChar: # 落入死状态
                    state = -1
                    
            elif state == 18: # ","接受状态
                self.accept_state = 18 # 为","接受状态，更新最新接受state
                self.accept_string_index = self.current_string_index # 为接受状态，更新最新接受index
                NextChar = self.get_next_char_advanced()
                if NextChar is None:
                    break # 已经读完，退出自动机准备善后
                
                # 状态转换（没有非死状态的状态转换）
                if NextChar: # 落入死状态
                    state = -1
                    
            elif state == 19: # "["接受状态
                self.accept_state = 19 # 为"["接受状态，更新最新接受state
                self.accept_string_index = self.current_string_index # 为接受状态，更新最新接受index
                NextChar = self.get_next_char_advanced()
                if NextChar is None:
                    break # 已经读完，退出自动机准备善后
                
                # 状态转换（没有非死状态的状态转换）
                if NextChar: # 落入死状态
                    state = -1
                    
            elif state == 20: # "]"接受状态
                self.accept_state = 20 # 为"]"接受状态，更新最新接受state
                self.accept_string_index = self.current_string_index # 为接受状态，更新最新接受index
                NextChar = self.get_next_char_advanced()
                if NextChar is None:
                    break # 已经读完，退出自动机准备善后
                
                # 状态转换（没有非死状态的状态转换）
                if NextChar: # 落入死状态
                    state = -1              
        
            elif state == 21: # "{"接受状态
                self.accept_state = 21 # 为"{"接受状态，更新最新接受state
                self.accept_string_index = self.current_string_index # 为接受状态，更新最新接受index
                NextChar = self.get_next_char_advanced()
                if NextChar is None:
                    break # 已经读完，退出自动机准备善后
                
                # 状态转换（没有非死状态的状态转换）
                if NextChar: # 落入死状态
                    state = -1
                    
            elif state == 22: # "}"接受状态
                self.accept_state = 22 # 为"}"接受状态，更新最新接受state
                self.accept_string_index = self.current_string_index # 为接受状态，更新最新接受index
                NextChar = self.get_next_char_advanced()
                if NextChar is None:
                    break # 已经读完，退出自动机准备善后
                
                # 状态转换（没有非死状态的状态转换）
                if NextChar: # 落入死状态
                    state = -1
                    
            elif state == 23: # "number"接受状态
                self.accept_state = 23 # 为"number"接受状态，更新最新接受state
                self.accept_string_index = self.current_string_index # 为接受状态，更新最新接受index，确保最长匹配
                NextChar = self.get_next_char_advanced()
                if NextChar is None:
                    break # 已经读完，退出自动机准备善后
                
                # 状态转换
                if NextChar in ["0", "1", "2", "3", "4", "5", "6", "7", "8", "9"]:
                    state = 23
                elif NextChar == ".":
                    state = 24
                else: # 落入死状态
                    state = -1
                    
            elif state == 24: # 非接受状态
                NextChar = self.get_next_char_advanced()
                if NextChar is None:
                    break # 已经读完，退出自动机准备善后
                
                # 状态转换
                if NextChar in ["0", "1", "2", "3", "4", "5", "6", "7", "8", "9"]:
                    state = 25
                else: # 落入死状态
                    state = -1
                    
            elif state == 25: # "number"接受状态
                self.accept_state = 25 # 为"number"接受状态，更新最新接受state
                self.accept_string_index = self.current_string_index # 为接受状态，更新最新接受index，确保最长匹配
                NextChar = self.get_next_char_advanced()
                if NextChar is None:
                    break # 已经读完，退出自动机准备善后
                
                # 状态转换
                if NextChar in ["0", "1", "2", "3", "4", "5", "6", "7", "8", "9"]:
                    state = 25
                else: # 落入死状态
                    state = -1
            
            elif state == 26: # 非接受状态，处理负数
                NextChar = self.get_next_char_advanced()
                if NextChar is None:
                    break # 已经读完，退出自动机准备善后
                
                # 状态转换
                if NextChar in ["0", "1", "2", "3", "4", "5", "6", "7", "8", "9"]:
                    state = 23
                else: # 落入死状态
                    state = -1
                
            elif state == -1: # 死状态
                return self.deal_dead_state() # 处理死状态，得到最长匹配结果

            else: # 其他状态
                raise Exception("json 解析器内部错误!")
        # 善后处理，得到当前结果
        return self.deal_dead_state()        
    
    
    # 辅助函数get_match_result()
    def get_match_result(self, match_type: str) -> str:
        match_result = self.text[(self.parsed_string_index + 1) : (self.accept_string_index + 1)] # 最长匹配原则
        if match_type == "StringOrKey":
            match_result = get_string_value(match_result)
        elif match_type == "number":
            match_result = str_to_number(match_result)
        elif match_type == "null":
            match_result = None
        elif match_type == "true":
            match_result = True
        elif match_type == "false":
            match_result = False
        
        # 更新已解析的字符index和current_string_index（重要）
        self.parsed_string_index = self.current_string_index = self.accept_string_index
        # 重置接受
        self.accept_state = -1
        self.accept_string_index = -1
        return match_result
    
    # 处理死状态（亦是善后函数）
    def deal_dead_state(self) -> Token | None:
        if self.accept_state == -1:
            raise Exception("json解析过程中出现词法错误!")
        elif self.accept_state == 1: # 是"空白"接受状态，应该再启动一次词法分析获得结果（即使串读完也无所谓，会得到None）、
            self.get_match_result("Ws") # 这里调用是为了更新已处理index和重置接收状态
            return self.get_next_token()
        elif self.accept_state == 3: # 是"StringOrKey"接受状态，返回接受内容，重置接受
            return Token("StringOrKey", self.get_match_result("StringOrKey"))
        elif self.accept_state == 7: # 是"true"接受状态
            return Token("true", self.get_match_result("true"))
        elif self.accept_state == 12: # 是"false"接受状态
            return Token("false", self.get_match_result("false"))
        elif self.accept_state == 16: # 是"null"接受状态
            return Token("null", self.get_match_result("null"))
        elif self.accept_state == 17: # 是":"接受状态
            return Token(":", self.get_match_result(":"))
        elif self.accept_state == 18: # 是","接受状态
            return Token(",", self.get_match_result(","))
        elif self.accept_state == 19: # 是"["接受状态
            return Token("[", self.get_match_result("["))
        elif self.accept_state == 20: # 是"]"接受状态
            return Token("]", self.get_match_result("]"))
        elif self.accept_state == 21: # 是"{"接受状态
            return Token("{", self.get_match_result("{"))
        elif self.accept_state == 22: # 是"}"接受状态
            return Token("}", self.get_match_result("}"))
        elif self.accept_state == 23: # 是"number"接受状态
            return Token("number", self.get_match_result("number"))
        elif self.accept_state == 25: # 是"number"接受状态
            return Token("number", self.get_match_result("number"))
            


        

