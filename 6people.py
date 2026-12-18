import random
import streamlit as st
import time

if 'players' not in st.session_state:
    st.session_state.players = None
if 'dead_players' not in st.session_state:
    st.session_state.dead_players = {i: 0 for i in range(1, 7)}
if 'current_user' not in st.session_state:
    st.session_state.current_user = 1  
if 'show_card' not in st.session_state:
    st.session_state.show_card = False
if 'night_step' not in st.session_state:
    st.session_state.night_step = 0
if 'night_results' not in st.session_state:
    st.session_state.night_results = {"kill": 0, "guard": 0, "save": 0, "poison": 0, "mute": 0, "check": 0}
if 'game_state' not in st.session_state:
    st.session_state.game_state = "setup"
    st.session_state.rules = {}
    st.session_state.if_poi_used = False
    st.session_state.if_can_save = True
    st.session_state.gopoi = 0
if 'gopoi' not in st.session_state:
    st.session_state.gopoi = 0
if 'shoot' not in st.session_state:
    st.session_state.shoot = False
if 'witch' not in st.session_state:
    st.session_state.witch = 0
if 'check_history' not in st.session_state:
    st.session_state.check_history = {i: 0 for i in range(1, 7)}
if 'gonight' not in st.session_state:
    st.session_state.gonight = False
if 'lanimu' not in st.session_state:
    st.session_state.lanimu = 0
if 'lanigu' not in st.session_state:
    st.session_state.lanigu = 0
if 'rehurt' not in st.session_state:
    st.session_state.rehurt = True
#poi=毒
st.markdown("""
    <style>
    /* 引入 Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Noto+Sans+TC:wght@400;700&display=swap');

    /* 改掉整個 App 的字體 */
    html, body, [class*="css"] {
        font-family: 'Noto Sans TC', sans-serif;
    }
    h1, h2, h3 {
        color: #8B0000;
        text-shadow: 2px 2px 4px #00000033;
    }
    </style>
    """, unsafe_allow_html=True)
def end_game():
    #之後再加綁票
    villager_count = 0
    wolf_count = 0
    god_count = 0
    for k,data in st.session_state.players.items():
        roles = data["ordered_roles"]
        for r in roles:
            if r == "民":
                villager_count += 1
            elif r == "禁言長老" or r == "守衛" or r == "女巫" or r == "預言家" or r == "白癡":
                god_count += 1
            elif any(w in r for w in ["狼", "惡靈騎士"]):
                wolf_count += 1

    if villager_count == 0:
        st.header("遊戲結束，狼人獲勝(屠民)")
        if st.session_state.game_state != "night":
            talk("遊戲結束 狼人獲勝.m4a")
        return True
    elif god_count == 0:
        st.header("遊戲結束，狼人獲勝(屠神)")
        if st.session_state.game_state != "night":
            talk("遊戲結束 狼人獲勝.m4a")
        return True
    elif wolf_count == 0:
        st.header("遊戲結束，好人獲勝")
        if st.session_state.game_state != "night":
            talk("遊戲結束 好人獲勝.m4a")
        st.balloons()
        return True
    else:
        return False
        
    #     for pid, data in st.session_state.players.items():
    #         roles = data["ordered_roles"]
    #         god_roles = ["女巫", "預言家", "守衛", "禁言長老", "白癡"]
    #         for role in roles:
    #             if role in god_roles:
    #                 god_count += 1
    #             if god_count == 0:
    #                 st.header("睜眼，遊戲結束，狼人獲勝")
                
    # for player_id, data in st.session_state.players.items():
    #     roles = data["ordered_roles"]

    #     if "狼王, 惡靈騎士" in roles:
    #         wolf = player_id
    #         if wolf ==0:
    #             st.header("睜眼，遊戲結束，好人獲勝")
def talk(path):
    st.markdown("""
        <style>
            audio {
                display: none;
            }
        </style>
    """, unsafe_allow_html=True)
    st.audio(path, autoplay=True)
st.title("雙身分六人局")
st.divider()
if st.session_state.players == None:
    if st.button("發牌！"):
        role_pool = ["狼王", "惡靈騎士", "預言家", "女巫", "禁言長老", "守衛", "白癡", "民", "民", "民", "民", "民"]
        random.shuffle(role_pool)

        temp_players = {}
        for i in range(1, 7):
            r1 = role_pool.pop()
            r2 = role_pool.pop()

            is_wolf = r1 in ["狼王", "惡靈騎士"] or r2 in ["狼王", "惡靈騎士"]
            if is_wolf:
                the_role = []
                for g in [r1, r2]:
                    if g in ["狼王", "惡靈騎士"]:
                        the_role.append(g)
                    else:
                        the_role.append(f"狼({g})")
            else:
                the_role = [r1, r2]
            
            temp_players[i] = {
                "initial_cards": the_role[:],
                "iswolf": is_wolf,
                "lives": 2,
                "ordered_roles": the_role[:]
            }
        st.session_state.players = temp_players
        st.session_state.game_state = "set"
        
        st.rerun()

if st.session_state.game_state == "set":    
    i = st.session_state.current_user
    
    if i <= 6:
        # 看牌
        if not st.session_state.show_card:
            if st.button(f"我是 {i} 號，我要看牌"):
                st.session_state.show_card = True
                st.rerun()
        
        # 選擇上面那張
        else:
            p = st.session_state.players[i]
            choice = st.selectbox(
                f"玩家 {i}，請選擇你要放上面的牌", 
                options=p["initial_cards"],
                key=f"p{i}_choice"
            )
            
            
            other_card = p["initial_cards"][1] if choice == p["initial_cards"][0] else p["initial_cards"][0]
            st.session_state.players[i]["ordered_roles"] = [choice, other_card]
            st.info(f"你目前的配置：上層 **{choice}** / 下層 **{other_card}**")
            
            if st.button("選好了，換下一個人"):
                st.session_state.show_card = False # 下一個人進來前先遮住
                st.session_state.current_user += 1 
                st.rerun()
    else:
        st.success("所有玩家配置完成！")
        for pid in st.session_state.players:
            if len(st.session_state.players[pid]["ordered_roles"]) > 0:
                if st.session_state.players[pid]["ordered_roles"][0] == "女巫":
                    st.session_state.witch = pid
        
        if st.button("進入天黑請閉眼"):
            talk("天黑請閉眼.m4a")
            st.session_state.game_state = "night"
            st.session_state.night_step = 0    
            time.sleep(8)
            st.rerun()

if  st.session_state.game_state == "night":
    
    role_called_order = ["禁言長老", "守衛", "狼人", "女巫", "預言家"]
    if st.session_state.night_step >= len(role_called_order):
        time.sleep(3)
        st.session_state.game_state = "beforeday"
        st.rerun()
    else:
        current_role = role_called_order[st.session_state.night_step]
        st.header(f"{current_role}請睜眼")
        if current_role == "禁言長老":
            talk("禁言長老請睜眼.m4a")
        elif current_role == "守衛":
            talk("守衛請睜眼.m4a")
        elif current_role == "狼人":
            talk("狼人請睜眼.m4a")
        elif current_role == "女巫":
            talk("女巫請睜眼.m4a")
            time.sleep(3)
        elif current_role == "預言家":
            talk("預言家請睜眼.m4a")
        #這段之後改成判斷有沒有這個玩家
        for pid in st.session_state.players:
            if len(st.session_state.players[pid]["ordered_roles"]) > 0:
                if st.session_state.players[pid]["ordered_roles"][0] == current_role:
                    st.session_state.acting = True
                if current_role == "狼人":
                    if any(w in st.session_state.players[pid]["ordered_roles"][0] for w in ["狼", "惡靈騎士"]):
                        st.session_state.acting = True
                
        if st.session_state.get("acting", False):
            with st.container(border=True):
                        
                if current_role == "禁言長老":
                    if 'muteornot' not in st.session_state:
                        st.session_state.muteornot = False
                    if not st.session_state.muteornot:
                        ymute, nmute = st.columns(2)
                        with ymute:
                            if st.button("哪次不禁"):
                                st.session_state.muteornot = True
                                st.rerun()
                        with nmute:
                            if st.button("阿彌陀佛，怎麼可以剝奪別人的發言權"):
                                with st.spinner("假裝你正在思考..."):
                                    wait = random.randint(3, 8)
                                    time.sleep(wait)
                                talk("禁言長老請閉眼.m4a")
                                time.sleep(5)
                                st.session_state.lanimu = 0
                                st.session_state.acting = False
                                st.session_state.night_step += 1
                                st.rerun()
                    if st.session_state.muteornot:
                        potential_mute = [1,2,3,4,5,6]
                        def pickmute(option):
                            if len(st.session_state.players[option]["ordered_roles"]) > 0:
                                if option == st.session_state.lanimu:
                                    return f"{option}號(不能連禁同一個人)"
                                else:
                                    return f"{option}號"
                            else:
                                return f"{option}號(他死透了)"
                        target_muted = st.radio(
                            "你要讓誰的嘴巴閉閉?",
                            potential_mute,
                            format_func = pickmute,
                            horizontal = True
                        )
                        if st.button("確認禁言"):
                            if len(st.session_state.players[target_muted]["ordered_roles"]) > 0:
                                if target_muted == st.session_state.lanimu:
                                    st.error("調皮ㄟ，就不能連禁")
                                else:
                                    talk("禁言長老請閉眼.m4a")
                                    time.sleep(7)
                                    st.session_state.night_results["mute"] = target_muted
                                    st.session_state.lanimu = target_muted
                                    st.session_state.acting = False
                                    st.session_state.muteornot = False
                                    st.session_state.night_step += 1
                                    st.rerun()
                            else:
                                st.error("行行好吧，他都死透了")

                if current_role == "守衛":
                    if 'guardornot' not in st.session_state:
                        st.session_state.guardornot = False                     
                    if not st.session_state.guardornot:                
                        yguard, nguard = st.columns(2)
                        with yguard:
                            if st.button("我要守人"):
                                st.session_state.guardornot = True                           
                                st.rerun()
                        with nguard:
                            if st.button("不然還是空守好了"):
                                with st.spinner("假裝你正在思考..."):
                                    wait = random.randint(3, 8)
                                    time.sleep(wait)
                                talk("守衛請閉眼.m4a")
                                time.sleep(3)
                                st.session_state.lanigu = 0
                                st.session_state.acting = False
                                st.session_state.night_step += 1
                                st.rerun()
                    if st.session_state.guardornot:
                        potential_guard = [1,2,3,4,5,6]
                        def pickguard(option):
                            if len(st.session_state.players[option]["ordered_roles"]) > 0:
                                if option == st.session_state.lanigu:
                                    return f"{option}號(不能連守同一個人)"
                                else:
                                    return f"{option}號"
                            else:
                                return f"{option}號(不能守死人)"
                        target_guarded = st.radio(
                            "你要守誰?",
                            potential_guard,
                            format_func = pickguard,
                            horizontal = True
                        )
                        if st.button("確認守護"):
                            if len(st.session_state.players[target_guarded]["ordered_roles"]) > 0:
                                if target_guarded == st.session_state.lanigu:
                                    st.error("調皮ㄟ，就不能連守")
                                else:
                                    with st.spinner("假裝你正在思考..."):
                                        wait = random.randint(3, 8)
                                        time.sleep(wait)
                                    talk("守衛請閉眼.m4a")
                                    time.sleep(7)
                                    st.session_state.night_results["guard"] = target_guarded
                                    st.session_state.lanigu = target_guarded
                                    st.session_state.acting = False
                                    st.session_state.guardornot = False
                                    st.session_state.night_step += 1
                                    st.rerun()
                            else:
                                st.error("我484說過不能守死人?")
                        
                if current_role == "狼人":
                    potential_kill = [1,2,3,4,5,6]
                    def pickkill(option):
                        if len(st.session_state.players[option]["ordered_roles"]) > 0:
                            if st.session_state.players[option]["ordered_roles"][0] == "惡靈騎士":
                                return f"{option}號(惡靈騎士不能自刀)"
                            else:
                                return f"{option}號"
                        else:
                            return f"{option}號(阿喔他死透透了)"
                    target_killed = st.radio("請選擇你們今晚要刀的對象", potential_kill, format_func=pickkill, horizontal=True)
                    
                    if st.button("確認下刀"):
                        if len(st.session_state.players[target_killed]["ordered_roles"]) > 0:
                            if st.session_state.players[target_killed]["ordered_roles"][0] == "惡靈騎士":
                                st.error("就說不能自刀喜勒考")
                            else:                                
                                with st.spinner("假裝你正在思考..."):
                                    wait = random.randint(3, 8)
                                    time.sleep(wait)
                                talk("狼人請閉眼.m4a")
                                time.sleep(7)
                                st.session_state.night_results["kill"] = target_killed
                                st.session_state.acting = False
                                        #acting = 此人結束動作
                                st.session_state.night_step += 1
                                st.rerun()
                        else:
                            st.error("請不要鞭屍")

                if current_role == "女巫":
                    target_killed = st.session_state.night_results.get("kill", 0)

                    if st.session_state.gopoi == 0:
                        if st.session_state.get("if_can_save", False):
                            st.session_state.gopoi = 0
                            if target_killed == st.session_state.witch:
                                st.subheader("你被殺了，可惜女巫不自救")
                                if st.button("了解"):
                                    st.session_state.gopoi = 1
                                    st.rerun()
                            elif target_killed == 0:
                                st.subheader("沒有人被刀")
                                if st.button("好我知道了"):
                                    st.session_state.gopoi = 1
                                    st.rerun()
                            else:
                                st.subheader(f"今晚{target_killed}號被殺了，你要救他嗎?")
                                save, dontsave = st.columns(2)
                                with save:
                                    if st.button("救"):
                                        talk("女巫請閉眼.m4a")
                                        time.sleep(7)
                                        st.session_state.if_can_save = False
                                        st.session_state.night_results["save"] = target_killed
                                        st.session_state.night_step += 1
                                        st.session_state.acting = False
                                        st.session_state.gopoi = 0
                                        st.rerun()
                                with dontsave:
                                    if st.button("不救"):
                                        st.session_state.gopoi = 1
                                        st.rerun()
                        else:
                            st.session_state.gopoi = 1
                            st.rerun()
                                            
                    elif st.session_state.gopoi == 1:
                        if not st.session_state.get("if_poi_used", False):
                            st.subheader("你要使用毒藥嗎?你要毒誰呢?")
                            usepoi = st.toggle("哪次不毒")
                            if usepoi:
                                potential_target = [i for i in range(1,7) if i != st.session_state.witch]
                                def pickpoi(option):
                                    if len(st.session_state.players[option]["ordered_roles"]) > 0:
                                        return f"{option}號"
                                    else:
                                        return f"{option}號(死透了)"
                                target = st.radio("你要毒的對象是", potential_target, format_func=pickpoi, horizontal=True)
                                if len(st.session_state.players[target]["ordered_roles"]) > 0:
                                    if st.button("就是他了嘿嘿嘿"):
                                        talk("女巫請閉眼.m4a")
                                        time.sleep(7)
                                        st.session_state.night_results["poison"] = target
                                        st.session_state.if_poi_used = True
                                        st.session_state.acting = False
                                        st.session_state.night_step += 1
                                        st.session_state.gopoi = 0
                                        st.rerun()
                                else:
                                    st.error("放過他吧，都死透了")
                                    
                            if st.button("怎麼可以毒人，阿彌陀佛"):
                                talk("女巫請閉眼.m4a")
                                time.sleep(7)
                                st.session_state.acting = False
                                st.session_state.night_step += 1
                                st.session_state.gopoi = 0
                                st.rerun()
                        else:
                            st.subheader("真可惜，你沒有藥了")
                            wait = random.randint(5, 10)
                            time.sleep(wait)
                            talk("女巫請閉眼.m4a")
                            time.sleep(7)
                            st.session_state.acting = False
                            st.session_state.night_step += 1
                            st.session_state.gopoi = 0
                            st.rerun()

                if current_role == "預言家":
                    potential_check = [1,2,3,4,5,6]
                    def pickcheck(option):
                        role = st.session_state.players[option]["ordered_roles"]
                        if len(role) > 0:
                            if st.session_state.check_history[option] == 1:
                                if any(w in role[0] for w in ["狼", "惡靈騎士"]):
                                    return f"{option}號(狼人)"
                                else:
                                    return f"{option}號(好人)"
                            else:
                                return f"{option}號"
                        else:
                            return f"{option}號(死透了)"

                    target = st.radio("請選擇你要查驗的對象", potential_check, format_func=pickcheck, horizontal = True)
                    if 'checked_result' not in st.session_state:
                        if st.button("確認查驗"):
                            if len(st.session_state.players[target]["ordered_roles"]) > 0:
                                st.session_state.night_results["check"] = target
                                st.session_state.check_history[target] = 1
                                p_data = st.session_state.players[target]
                                top_role = p_data["ordered_roles"][0]

                                check = any(w in top_role for w in ["狼", "惡靈騎士", "狼王"])
                                result_msg = f"{target} 號玩家的身分是：{'狼人' if check else '好人'}"
                                st.session_state.checked_result = result_msg
                                st.rerun()
                            else:
                                st.error("預言家不是驗屍官")
                    else:
                        st.success(st.session_state.checked_result)
                        if st.button("我看完了，請閉眼"):
                            talk("預言家請閉眼.m4a")
                            time.sleep(7)
                            del st.session_state.checked_result
                            st.session_state.acting = False
                            st.session_state.night_step += 1
                            st.rerun()

        else:
            if st.button("skip"):
                st.session_state.night_step += 1
                st.session_state.acting = False
                st.rerun()
            st.warning("你是誰你為什麼睜眼")
            time.sleep(9)
            wait = random.randint(5,10)
            time.sleep(wait)
            if current_role == "禁言長老":
                talk("禁言長老請閉眼.m4a")
            elif current_role == "守衛":
                talk("守衛請閉眼.m4a")
            elif current_role == "狼人":
                talk("狼人請閉眼.m4a")
            elif current_role == "女巫":
                talk("女巫請閉眼.m4a")
            elif current_role == "預言家":
                talk("預言家請閉眼.m4a")
            time.sleep(7)
            st.session_state.night_step += 1
            st.rerun()

elif st.session_state.game_state == "beforeday":
    if st.button("發言結束開始投票"):
        st.session_state.game_state = "day" 
        st.session_state.night_results = {"kill": 0, "guard": 0, "save": 0, "poison": 0, "mute": 0, "check": 0}
        st.session_state.night_step = 0 
        st.rerun()
    st.title("天亮了")
    talk("天亮了.m4a")
    time.sleep(2)
    be_killed = []
    res = st.session_state.night_results
            #result= res
    killed = res.get("kill", 0)
    poi = res.get("poison", 0)
    muted = res.get("mute", 0)
    saved = res.get("save", 0)
    guarded = res.get("guard", 0)
    checked = res.get("check", 0)

    if killed > 0:
        if killed == guarded and killed == saved:
            be_killed.append(killed)
        elif killed != saved and killed != guarded:
            be_killed.append(killed)
                #!= 是不等於
                #orderrole 是角色 惡靈騎士
    if poi > 0:
        if st.session_state.players[poi]["ordered_roles"][0] == "惡靈騎士":
            if st.session_state.rehurt == True:
                for pid in st.session_state.players:
                    if len(st.session_state.players[pid]["ordered_roles"]) > 0:
                        if st.session_state.players[pid]["ordered_roles"][0] == "女巫":
                            be_killed.append(pid)
                            st.session_state.rehurt = False
        else:
            be_killed.append(poi)

    if checked > 0:
        if st.session_state.players[checked]["ordered_roles"][0] == "惡靈騎士":
            if st.session_state.rehurt == True:
                for pid in st.session_state.players:
                    if len(st.session_state.players[pid]["ordered_roles"]) > 0:
                        if st.session_state.players[pid]["ordered_roles"][0] == "預言家":
                            be_killed.append(pid)
                            st.session_state.rehurt = False
            #detoni dead tonight
    deadresult = set(be_killed)
    if len(be_killed) > 0:
        for detoni in deadresult:
            st.session_state.dead_players[detoni] += 1
            if st.session_state.dead_players[detoni] == 1:
                st.session_state.players[detoni]["ordered_roles"].pop(0)
                
            elif st.session_state.dead_players[detoni] == 2:
                st.session_state.players[detoni]["ordered_roles"].pop(0)
    if not deadresult:
        st.info("昨晚是個平安夜")
        st.audio("昨晚是個平安夜.m4a", autoplay=True)
        time.sleep(6)
    else:
        talk("昨晚.m4a")
        st.error(f"昨晚，{'、'.join(map(str, deadresult))} 號被殺死了")
        time.sleep(2)
        for pid in range(1,7):
            if pid in deadresult:
                talk(f"{pid}號.m4a")
                time.sleep(1.5)
        talk("死了.m4a")
        time.sleep(2)
    if end_game():
        st.stop()
    if muted > 0:
        st.warning(f"哈，笑死。{muted} 號被禁言了，有人看你不爽...這時候你知道你要幹啥了吧~(嘻嘻嘻)")
        talk(f"{muted}號.m4a")
        time.sleep(2)
        talk("被禁言了.m4a")
        time.sleep(3)
    else:
        st.write("昨晚沒有人被禁言。")
        talk("昨晚沒有人被禁言.m4a")
        
elif st.session_state.game_state == "day":
    
    with st.container(border= True):
        if st.button("天黑請閉眼"):
                talk("天黑請閉眼.m4a")
                time.sleep(7)
                st.session_state.game_state = "night"
                st.session_state.night_step = 0    
                wait = random.randint(3, 8)
                time.sleep(wait)#之後改成有人講天黑請閉眼blablabla的   
                st.rerun()
        st.header("投票耶~")
        if not st.session_state.shoot:
            potential_vote = [1,2,3,4,5,6]
            def pickvote(option):
                if len(st.session_state.players[option]["ordered_roles"]) > 0:
                    return f"{option}號"
                else:
                    return f"{option}號(死透了請寬恕他)"
            pvo = st.radio("請選擇要被投出的對象", potential_vote, format_func=pickvote, horizontal = True)
            if st.button("就決定是他了"):
                if len(st.session_state.players[pvo]["ordered_roles"]) > 0:
                    if st.session_state.players[pvo]["ordered_roles"][0] == "白癡":
                        st.subheader("哎呀他是白癡，請記得他失去了他的投票權")
                        #st.session_state.gonight = True
                        time.sleep(2)
                    else:
                        if st.session_state.players[pvo]["ordered_roles"][0] =="狼王":
                            st.session_state.shoot = True
                        st.session_state.dead_players[pvo] += 1
                        if st.session_state.dead_players[pvo] == 1:
                            st.session_state.players[pvo]["ordered_roles"].pop(0)
                        elif st.session_state.dead_players[pvo] == 2:
                            st.session_state.players[pvo]["ordered_roles"].pop(0)
                        st.subheader(f"{pvo}號被票死了")
                        talk(f"{pvo}號.m4a")
                        time.sleep(2)
                        talk("被票死了.m4a")
                        time.sleep(7)
                    if end_game():
                        st.stop()
                    st.rerun()
                else:
                    st.error("請投一個活人")
        else:
            st.info("狼王開槍AAOA")
            potential_shot = [1,2,3,4,5,6]
            def pickshot(option):
                if len(st.session_state.players[option]["ordered_roles"]) > 0:
                    return f"{option}號"
                else:
                    return f"{option}號(死透了墳墓帶不走)"
            wolfgun = st.radio("請選擇要被開槍帶走的對象", potential_shot, format_func=pickshot, horizontal = True)
            if st.button("就是他了，跟我走ㄅ"):
                if len(st.session_state.players[wolfgun]["ordered_roles"]) > 0:
                    st.info(f"{wolfgun}號被帶走了")
                    talk(f"{wolfgun}號.m4a")
                    time.sleep(2)
                    talk("被帶走了.m4a")
                    time.sleep(3)
                    st.session_state.dead_players[wolfgun] += 1
                    if st.session_state.dead_players[wolfgun] == 1:
                        st.session_state.players[wolfgun]["ordered_roles"].pop(0)
                            
                    elif st.session_state.dead_players[wolfgun] == 2:
                        st.session_state.players[wolfgun]["ordered_roles"].pop(0)
                    if end_game():
                        st.stop()
                    st.session_state.shoot = False
                else:
                    st.error("這是毀損屍體罪!!!")            
#else:
    #st.info("你是智障嗎怎麼還不開始")
if st.session_state.players:
    with st.sidebar:
        #公版
        st.subheader("全場生命狀態")
        cols = st.columns(2)
        for i in range(1, 7):
            lives = len(st.session_state.players[i]["ordered_roles"])
            col_idx = 0 if i <= 3 else 1
            with cols[col_idx]:
                if lives > 0:
                    st.write(f"**{i}號**: {'❤️' * lives}")
                else:
                    st.write(f"~~{i}號: 💀 出局~~")
        
        st.divider()

        #當前操作者
        # if st.session_state.game_state == "night":
        #     steps = ["禁言長老", "守衛", "狼人", "女巫", "預言家"]
        #     current_active = steps[st.session_state.night_step % len(steps)] 
            
        #     st.subheader(f"📖 {current_active}專屬紀錄")

        #     if current_active == "狼人":
        #         wolves = [i for i, p in st.session_state.players.items() 
        #                 if len(p["ordered_roles"]) > 0 and "狼" in p["ordered_roles"][0]]
        #         st.warning(f"隊友名單：{', '.join(map(str, wolves))}")

        #     elif current_active == "預言家":
        #         for pid, res in st.session_state.check_history.items():
        #             if res != 0:
        #                 st.success(f"{pid} 號驗人結果：已存檔")

        #     elif current_active == "守衛":
        #         if st.session_state.lanigu:
        #             st.info(f"🚫 昨晚守過：{st.session_state.lanigu} 號")
        #             st.caption("今晚不能重複守護同一個人喔！")
        #         else:
        #             st.info("小心乃穿")

        #     elif current_active == "禁言長老":
        #         if st.session_state.lanimu:
        #             st.info(f"🔇 昨晚禁言：{st.session_state.lanimu} 號")
        #         else:
        #             st.info("請你禁一個活人")

        #     st.divider()
        with st.expander("⚠️ 重置與除錯"):
            if st.button("☄️ 全局重啟遊戲"):
                st.session_state.clear()
                st.rerun()
        with st.expander("偷偷看身分"):
            with st.expander("上面那張"):
                cols = st.columns(2)
                for i in range(1,7):
                    if len(st.session_state.players[i]["ordered_roles"]) > 0:
                        cha = st.session_state.players[i]["ordered_roles"][0]
                    else:
                        cha = "死透了"
                    cha_idx = 0 if i <= 3 else 1
                    with cols[cha_idx]:
                        st.write(f"{i}號:{cha}")
            with st.expander("下面那張"):
                cols = st.columns(2)
                for i in range(1,7):
                    if len(st.session_state.players[i]["ordered_roles"]) == 2:
                        cha = st.session_state.players[i]["ordered_roles"][1]
                    elif len(st.session_state.players[i]["ordered_roles"]) == 0:
                        cha = "死透了"
                    elif len(st.session_state.players[i]["ordered_roles"]) == 1:
                        cha = "沒有了"
                    cha_idx = 0 if i <= 3 else 1
                    with cols[cha_idx]:
                        st.write(f"{i}號:{cha}")
