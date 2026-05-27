import streamlit as st
import copy
import random

# ==================== 1. 网页超萌视觉与布局配置 ====================
st.set_page_config(page_title="数独侦探大课堂", page_icon="🧩", layout="centered")

st.markdown("""
    <style>
    .stHorizontalBlock {
        justify-content: center !important;
        gap: 5px !important;
    }
    /* 紧凑型 9x9 黄金方阵输入框 */
    div[data-testid="stTextInput"] {
        width: 42px !important;
        margin: 0px !important;
        padding: 0px !important;
    }
    div[data-testid="stTextInput"] input {
        width: 42px !important;
        height: 42px !important;
        padding: 0px !important;
        text-align: center !important;
        font-size: 20px !important;
        font-weight: bold !important;
        color: #1E88E5 !important;
        border: 2px solid #4A90E2 !important;
        border-radius: 6px !important;
        background-color: #F0F8FF !important;
    }
    div[data-testid="stTextInput"] input:focus {
        border-color: #FF9800 !important;
        background-color: #FFFDE7 !important;
        color: #E65100 !important;
        box-shadow: 0 0 8px #FFB74D !important;
    }
    div.stButton > button {
        width: 100%;
        font-weight: bold;
    }
    </style>
""", unsafe_allow_html=True)

# ==================== 2. 内置经典数独题库 ====================
SUDOKU_BANK = [
    # 题库 1：入门简单
    [
        [0, 0, 0, 8, 0, 0, 0, 0, 3], [0, 4, 0, 0, 9, 0, 0, 0, 1], [0, 6, 9, 0, 0, 5, 7, 0, 2],
        [8, 0, 0, 6, 0, 0, 2, 7, 4], [2, 0, 0, 5, 8, 0, 0, 0, 6], [0, 0, 0, 0, 2, 9, 0, 0, 5],
        [5, 0, 0, 9, 0, 0, 0, 0, 8], [0, 0, 1, 0, 7, 8, 0, 0, 9], [9, 0, 0, 2, 5, 1, 4, 6, 7]
    ],
    # 题库 2：巧思中等
    [
        [5, 3, 0, 0, 7, 0, 0, 0, 0], [6, 0, 0, 1, 9, 5, 0, 0, 0], [0, 9, 8, 0, 0, 0, 0, 6, 0],
        [8, 0, 0, 0, 6, 0, 0, 0, 3], [4, 0, 0, 8, 0, 3, 0, 0, 1], [7, 0, 0, 0, 2, 0, 0, 0, 6],
        [0, 6, 0, 0, 0, 0, 2, 8, 0], [0, 0, 0, 4, 1, 9, 0, 0, 5], [0, 0, 0, 0, 8, 0, 0, 7, 9]
    ],
    # 题库 3：烧脑挑战
    [
        [0, 0, 5, 3, 0, 0, 0, 0, 0], [8, 0, 0, 0, 0, 0, 0, 2, 0], [0, 7, 0, 0, 1, 0, 5, 0, 0],
        [4, 0, 0, 0, 0, 5, 3, 0, 0], [0, 1, 0, 0, 7, 0, 0, 0, 6], [0, 0, 3, 2, 0, 0, 0, 8, 0],
        [0, 6, 0, 5, 0, 0, 0, 0, 9], [0, 0, 4, 0, 0, 0, 0, 3, 0], [0, 0, 0, 0, 0, 9, 7, 0, 0]
    ]
]

def load_random_puzzle():
    """从题库随机抽一题并转化为字符串矩阵"""
    raw = random.choice(SUDOKU_BANK)
    st.session_state.default_matrix = [[str(x) if x != 0 else "" for x in row] for row in raw]
    st.session_state.source_puzzle = copy.deepcopy(raw) # 记录原始谜题

# ==================== 3. 核心数学与精确排查逻辑 ====================
def get_detailed_analysis(board, row, col):
    row_nums = sorted(list(set([board[row][i] for i in range(9) if board[row][i] != 0])))
    col_nums = sorted(list(set([board[i][col] for i in range(9) if board[i][col] != 0])))
    
    box_row, box_col = 3 * (row // 3), 3 * (col // 3)
    box_nums = []
    for i in range(box_row, box_row + 3):
        for j in range(box_col, box_col + 3):
            if board[i][j] != 0:
                box_nums.append(board[i][j])
    box_nums = sorted(list(set(box_nums)))
    
    all_seen = sorted(list(set(row_nums + col_nums + box_nums)))
    candidates = sorted(list(set(range(1, 10)) - set(all_seen)))
    
    return row_nums, col_nums, box_nums, all_seen, candidates

def solve_and_record(board, steps_list):
    filled_this_turn = []
    while True:
        empty_cells = []
        has_error = False
        
        for r in range(9):
            for c in range(9):
                if board[r][c] == 0:
                    _, _, _, _, cands = get_detailed_analysis(board, r, c)
                    if len(cands) == 0:
                        has_error = True 
                    empty_cells.append((r, c, cands))
        
        if not empty_cells:
            return True
        if has_error:
            for r_f, c_f in filled_this_turn:
                board[r_f][c_f] = 0
            return False 
            
        certain_cells = [cell for cell in empty_cells if len(cell[2]) == 1]
        
        if certain_cells:
            r, c, cands = certain_cells[0]
            val = cands[0]
            row_nums, col_nums, box_nums, all_seen, _ = get_detailed_analysis(board, r, c)
            
            steps_list.append({
                "board": copy.deepcopy(board),
                "pos": (r, c),
                "val": val,
                "type": "certain",
                "desc": f"🎯 **【火眼金睛页】观察 [第 {r+1} 行，第 {c+1} 列]**<br>"
                        f"1️⃣ 横看该行已有：`{row_nums}`<br>"
                        f"2️⃣ 竖看该列已有：`{col_nums}`<br>"
                        f"3️⃣ 围看九宫格已有：`{box_nums}`<br>"
                        f"⚠️ 它们合起来把 `{all_seen}` 都占满了！1到9里**只剩下【 {val} 】**没人选！所以这里必填 **{val}**。"
            })
            board[r][c] = val
            filled_this_turn.append((r, c))
            continue 
        else:
            break

    empty_cells.sort(key=lambda x: len(x[2]))
    r, c, cands = empty_cells[0]
    
    for val in cands:
        row_nums, col_nums, box_nums, all_seen, _ = get_detailed_analysis(board, r, c)
        steps_list.append({
            "board": copy.deepcopy(board),
            "pos": (r, c),
            "val": val,
            "type": "guess",
            "desc": f"🔮 **【魔法猜想页】观察 [第 {r+1} 行，第 {c+1} 列]**<br>"
                    f"📢 这格排除掉周围数字后，还剩下 `{cands}` 都可以填。<br>"
                    f"🚀 老师采用科学假设法，**先试着填入【 {val} 】**，看看后面能不能走通！"
        })
        
        board[r][c] = val
        if solve_and_record(board, steps_list):
            return True
            
        steps_list.append({
            "board": copy.deepcopy(board),
            "pos": (r, c),
            "val": val,
            "type": "backtrack",
            "desc": f"⏰ **【时光倒流页】回到 [第 {r+1} 行，第 {c+1} 列]**<br>"
                    f"❌ 哎呀！刚才在这里填入的【 {val} 】导致后面的格子打架冲突、没数可填了！<br>"
                    f"🔄 别气馁，我们拿出橡皮擦，**把 {val} 擦掉重新变回空格**，准备尝试下一个数字！"
        })
        board[r][c] = 0
        
    for r_f, c_f in filled_this_turn:
        board[r_f][c_f] = 0
    return False

def check_errors_only(board):
    """静态检查盘面是否有重复冲突的错误"""
    for r in range(9):
        for c in range(9):
            if board[r][c] != 0:
                val = board[r][c]
                # 检查行冲突
                if [board[r][i] for i in range(9)].count(val) > 1: return False
                # 检查列冲突
                if [board[i][c] for i in range(9)].count(val) > 1: return False
                # 检查宫冲突
                br, bc = 3 * (r // 3), 3 * (c // 3)
                box = [board[i][j] for i in range(br, br+3) for j in range(bc, bc+3)]
                if box.count(val) > 1: return False
    return True

# ==================== 4. 网页美化渲染函数 ====================
def render_html_board(board, initial_board, highlight_pos=None):
    html = "<table style='border-collapse: collapse; margin: 20px auto; border: 3px solid #333; text-align: center; font-family: sans-serif;'>"
    for r in range(9):
        html += "<tr>"
        for c in range(9):
            style = "width: 48px; height: 48px; font-size: 20px; font-weight: bold; border: 1px solid #ccc;"
            if r % 3 == 0 and r != 0: style += "border-top: 3px solid #333;"
            if c % 3 == 0 and c != 0: style += "border-left: 3px solid #333;"
            
            if (r // 3 + c // 3) % 2 == 0:
                style += "background-color: #F5F5F5;"
            else:
                style += "background-color: #FFFFFF;"
                
            if highlight_pos == (r, c):
                style += "background-color: #FFE082; color: #E65100; font-size: 22px;"
                val_str = f"🌟{board[r][c]}"
            else:
                if board[r][c] != 0:
                    val_str = str(board[r][c])
                    if initial_board[r][c] != 0:
                        style += "color: #333333;" # 原始题目数字：黑色
                    else: 
                        style += "color: #2E7D32;" # 推导数字：绿色
                else:
                    val_str = "&nbsp;"
                
            html += f"<td style='{style}'>{val_str}</td>"
        html += "</tr>"
    html += "</table>"
    return html

# ==================== 5. 网页前端页面设计 ====================
st.title("🧩 数独逻辑思维互动大课堂")

# 初始化 session 状态
if "started" not in st.session_state:
    st.session_state.started = False
    st.session_state.steps = []
    st.session_state.current_idx = 0
    st.session_state.initial_board = [[0]*9 for _ in range(9)]
    # 首次打开，自动盲盒加载一题
    load_random_puzzle()

# 【第一阶段：游戏主面板（自主填题 / 自我练习）】
if not st.session_state.started:
    st.subheader("🕵️‍♂️ 第一步：直接在下方格子里开练，或者填入你想解的题目")
    st.write("💡 *小提示：当前已为你随机挑选了一道精选题。如果你想做自己的题目，点“一键清空”自己填满即可！*")
    
    # 顶层功能按钮栏
    btn_cols_input = st.columns([1, 1])
    if btn_cols_input[0].button("🎲 盲盒抽题：随机换一题"):
        load_random_puzzle()
        st.rerun()
        
    if btn_cols_input[1].button("🧹 一键清空：我要自己出题"):
        st.session_state.default_matrix = [[""] * 9 for _ in range(9)]
        st.session_state.source_puzzle = [[0]*9 for _ in range(9)]
        st.rerun()

    # 渲染紧凑正方形 9x9 练习盘面
    user_board = []
    left_space, mid_grid, right_space = st.columns([1, 5, 1])
    
    with mid_grid:
        for r in range(9):
            cols = st.columns(9)
            row_cells = []
            for c in range(9):
                val_str = cols[c].text_input(
                    label=f"r{r}c{c}", 
                    value=st.session_state.default_matrix[r][c], 
                    max_chars=1,
                    key=f"in_{r}_{c}", 
                    label_visibility="collapsed"
                )
                val = int(val_str) if val_str.isdigit() and val_str in "123456789" else 0
                row_cells.append(val)
            user_board.append(row_cells)
        
    st.markdown("---")
    
    # 底部双机制按钮
    action_cols = st.columns([1, 1])
    
    # 机制A：自主练习检查
    if action_cols[0].button("✅ 帮我改作业：检查我的填法", type="secondary"):
        is_valid = check_errors_only(user_board)
        is_complete = all(cell != 0 for row in user_board for cell in row)
        
        if not is_valid:
            st.error("❌ 哎呀，发现有些格子里的数字起冲突打架了（同行/同列/同宫里有重复数字），快去调整一下吧！")
        elif is_valid and not is_complete:
            st.info("✨ 目前填过的格子全部正确！逻辑非常清晰，继续加油把剩下的空格填满吧！")
        else:
            st.balloons()
            st.success("🏆 满分！你太厉害了，靠自己的力量完美解开了这个数独魔法阵！")

    # 机制B：召唤AI解析
    if action_cols[1].button("🚀 不会做了？召唤助教老师看解析！", type="primary"):
        # 我们用“进入该页面时的原始状态线索”作为基准来拆解教学
        source_board = copy.deepcopy(st.session_state.source_puzzle)
        
        # 如果用户自己改动了某些数字，以当前格子上的所有数字作为教学基准
        if any(user_board[r][c] != 0 and st.session_state.source_puzzle[r][c] == 0 for r in range(9) for c in range(9)):
            source_board = copy.deepcopy(user_board)
            
        calc_board = copy.deepcopy(source_board)
        steps_accumulator = []
        
        success = solve_and_record(calc_board, steps_accumulator)
        
        if success and len(steps_accumulator) > 0:
            st.session_state.steps = steps_accumulator
            st.session_state.initial_board = copy.deepcopy(source_board)
            st.session_state.current_idx = 0
            st.session_state.started = True
            st.rerun()
        else:
            st.error("❌ 老师掐指一算，当前盘面上的数字在后续推导中会遇到死胡同（无解）。请检查是不是不小心自己填错或者题目抄错数字了哦！")

# 【第二阶段：分步解题教学面板】
else:
    st.subheader("👨‍🏫 第二步：跟着助教老师，一步步看懂学会！")
    
    steps = st.session_state.steps
    idx = st.session_state.current_idx
    current_step = steps[idx]
    
    percent = int(((idx + 1) / len(steps)) * 100)
    st.progress((idx + 1) / len(steps), text=f"🎒 破案进度：{percent}% (第 {idx+1} 步 / 共 {len(steps)} 步)")
    
    board_html = render_html_board(current_step["board"], st.session_state.initial_board, current_step["pos"])
    st.markdown(board_html, unsafe_allow_html=True)
    
    if current_step["type"] == "certain":
        st.success(current_step["desc"])
    elif current_step["type"] == "guess":
        st.info(current_step["desc"])
    else:
        st.warning(current_step["desc"])
        
    st.markdown("---")
    btn_cols = st.columns([1, 1, 1])
    
    if btn_cols[0].button("⬅️ 上一步", disabled=(idx == 0)):
        st.session_state.current_idx -= 1
        st.rerun()
        
    if btn_cols[1].button("➡️ 下一步", disabled=(idx == len(steps) - 1)):
        st.session_state.current_idx += 1
        st.rerun()
        
    if btn_cols[2].button("🔄 返回主面板（继续练习/换题）"):
        st.session_state.started = False
        st.rerun()
        
    if idx == len(steps) - 1:
        st.balloons()
        st.success("🎉 太赞了！整个数独魔法阵已经完全被你和老师一起解开啦！")