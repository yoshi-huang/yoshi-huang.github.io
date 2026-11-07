# Each screen has a paper version, a prediction, an explanation and a diagram.
# Choices may be single/multiple. Named fields require all values, including zeroes.
lessons=[]
def unit(key,topic,title,goal,refs,keyword):
    lessons.append(dict(key=key,topic=topic,title=title,goal=goal,refs=refs,keyword=keyword,steps=[]))
def step(head,scene,prompt,options,answer,why,english,tips,guide,source='自編'):
    opts=options.split('|') if isinstance(options,str) else []
    fields=[] if opts else options
    if opts:
        assert len(opts)==len(tips) and all((tips[i]=='')==(chr(65+i) in answer) for i in range(len(opts)))
    else: assert len(fields)==len(answer)==len(tips)
    lessons[-1]['steps'].append(dict(head=head,scene=scene,prompt=prompt,options=opts,fields=fields,
             answer=answer,why=why,english=english,tips=tips,guide=guide,source=source))

unit('nat','t17','NAT 回程送給誰？','沿著同一條連線往返，分清兩側的來源、目的與埠號。','16.8 9.22','位址轉換')
step('伺服器回信給 B','A、B 共用公開位址 138.76.29.7。B 對外用埠 5002 連到伺服器 S，現在 S 要回覆。','回程還在外網（WAN）時，目的端是哪一個？',
 '128.119.40.186:80|138.76.29.7:5002|10.0.0.2:3345','B',
 '去程從哪裡來，回程就先送回那裡。S 看到 B 使用公開埠 5002，所以回覆的目的端是 138.76.29.7:5002。','On the reply, S is the source. The WAN destination is 138.76.29.7:5002.',
 ['這是 S 的位址。讀到 reply 時先把 S 放在來源欄。','','這是 B 在內網的位址。封包還沒通過轉換器，先看 S 看到的來源。'],'選回程目的端，再沿著箭頭看封包。','改編')
step('同一個公開位址，兩個埠','轉換表左邊是公開埠，右邊是內網端點。5001 ↔ A（10.0.0.1:3345），5002 ↔ B（10.0.0.2:3345）。','回覆送到 5002，進入內網（LAN）時要改送到哪裡？',
 '10.0.0.1:3345|10.0.0.2:5002|10.0.0.2:3345','C',
 '用公開位址和埠對照同一列，目的 IP 與埠一起換回 10.0.0.2:3345。這就是本例的網路位址轉換（NAT）。','The NAT maps public port 5002 back to 10.0.0.2:3345.',
 ['這列對應 5001。兩台都用 3345，不能只靠內部埠來分辨。','主機找對了。5002 是公開埠，還要換回同一列的內部埠。',''],'選同一列的內部端點，答對後切換公開埠。','改編')
step('讓 B 再送一次請求','B 再送資料給 S。10.0.0.2:3345 對外使用 138.76.29.7:5002，S 固定在 128.119.40.186:80。','去程經過 NAT 時，哪兩個欄位被改寫？',
 '來源 IP 和來源埠|目的 IP 和目的埠|來源 IP 和目的埠','A',
 '去程改來源，回程改目的。兩邊的 IP 與埠都在 TCP 檢查碼的計算範圍內，轉換時要更新檢查碼。','The source IP in the TCP pseudo-header and the TCP source port change.',
 ['','回程才改目的。現在是 B 主動送資料給 S。','目的埠 80 是伺服器的服務埠，這次維持不變。'],'看箭頭選欄位，再切換去程與回程。','改編')
step('A → S','A sends from 10.0.0.1:3345 to 128.119.40.186:80. The NAT maps A to 138.76.29.7:5001.','Does the TCP header stay unchanged as A’s packet crosses the routers?',
 'Yes. Only the IP header changes.|No. The source port changes and the TCP checksum must be updated.|No. The destination port changes to 5001.','B',
 '題目問 TCP 標頭。本例來源埠由 3345 改為 5001，TCP 檢查碼也要更新。目的埠保持 80。','No. NAT rewrites the TCP source port and updates the checksum.',
 ['比較 A 的來源埠在兩側的值。','','核對 S 提供服務的埠號。'],'依題圖選擇結論和理由。','原題')

unit('ack','t12','少了一個 ACK，要重傳嗎？','切換遺失的是資料或確認，對照 GBN 和 SR 的重傳範圍。','6.36 6.30 6.31 6.32 6.35 6.43','可靠傳輸')
step('資料到了，確認沒回來','第 1–6 包依序到達，每包都送回確認訊息（ACK）。只有 ACK(3) 遺失，其餘在逾時前到達。','用 Go-Back-N（GBN）時，收到 ACK(4) 就能確認哪些包？',
 '只有第 4 包|第 1–3 包|第 1–4 包','C',
 '第 4 包以前沒有缺口。GBN 的 ACK(4) 一次確認到第 4 包，包含第 3 包。這叫累積確認。','GBN ACK(4) covers packets 1 through 4, including packet 3.',
 ['這是逐包確認的讀法。GBN 報的是已按順序收到的最高編號。','你停在 4 之前了。TCP ACK 指下一個期待的位元組，這裡 GBN 回報的是已收的封包號。',''],'猜 ACK(4) 的範圍，再看第 3 格是否補上。')
step('換成逐包確認','第 1–6 包都在視窗內，資料都到了。只有 ACK(3) 遺失，其餘確認都在逾時前到達。現在使用逐包確認的 Selective Repeat（SR）。','等到第 3 包逾時，要補送哪些包？',
 '只送 3|送 3、4、5、6|不必重傳','A',
 'SR 收到 ACK(4) 只標記第 4 包。最早未確認的號碼（base）停在 3，逾時只補 3。','The SR sender base stays at 3. Only packet 3 times out.',
 ['','4、5、6 已各自收到確認，不需再送。','接收端確實有第 3 包，但送端少了這一包的確認。'],'選出重傳集合，再切換協定比較送端紀錄。')
step('改成資料包遺失','第 1–6 包都已送出，這次第 3 包資料遺失。GBN 丟棄失序包，SR 有空間暫存。所有產生的確認都在逾時前到達。','第 3 包逾時，GBN 與 SR 各重傳幾包？',
 ['GBN 包數','SR 包數'],['4','1'],
 'GBN 只確認到 2，逾時重傳 3–6。SR 已分別確認 4–6，只補 3。','GBN retransmits 3–6. SR retransmits only 3.',
 ['第 3 包沒到，GBN 只能反覆回覆 ACK(2)。數一數 3 到 6。','SR 已暫存並確認後面三包，只有一個缺口。'],'填兩個包數，再切換遺失的位置。')
step('Selective Repeat','Window size is 4. Packet 2 is lost. Packets 0 and 1 are acknowledged. The receiver buffers 3, 4 and 5. Their ACKs reach the sender before retransmitted packet 2 is acknowledged. No new data is sent.','What happens when ACK2 arrives? Give the new sender base and the number of packets still awaiting ACKs.',
 ['New base','Unacked packets'],['6','0'],
 '送端已記下 3、4、5 的確認。收到 ACK(2) 後，從 2 一次越過這四格，base 到 6，沒有尚待確認的包。','The sender slides its base to 6. No packets remain outstanding.',
 ['從 2 起檢查哪些確認已經到達。','把剛收到的 ACK2 一起算進去。'],'依講義事件填兩個數值。','原題')

unit('crc','t3','CRC 傳送端和接收端各除什麼？','逐步做 XOR，翻轉一個位元，看收端餘數如何改變。','12.17 12.16','錯誤偵測')
step('先把除數放對','要傳資料 D = 1101。產生器 G = 1011，用來做循環冗餘檢查（CRC）。G 有 4 位，資料後先留 3 位給餘數。','傳送端計算餘數的第一行怎麼列？',
 '1101000 ÷ 1101|1101000 ÷ 1011|1101 ÷ 1011','B',
 '固定用 G 當除數。G 有 r + 1 位，就在 D 後補 r 個零。本例是 1101000 除以 1011。','Divide the padded data 1101000 by the generator 1011.',
 ['你把資料 D 放在除數的位置。兩端都用 G。','','除數對了。先補 3 個零，給檢查碼留位置。'],'選出被除數與除數，看補零的位置。')
step('消掉最左邊的 1','把 1011 對齊 1101000 最左邊的 1，得到 1011000。逐位做 XOR，也就是相同寫 0、不同寫 1，不借位。','1101000 XOR 1011000 等於多少？保留七位。',
 ['七位結果'],['0110000'],
 '第一步剩 0110000。每次把 G 對齊新的最左 1，直到只剩低三位。四次 XOR 後得到 001。','The remainder is 001. Append all three bits to 1101.',
 ['左起第一位 1 和 1 抵消。第二位 1 和 0 不同。檢查前導零。'],'填七位，再按第 2、3、4 步看除法。')
step('收端拿到完整字串','資料 1101 的三位餘數是 001，實際傳送 1101001。接收端也用 1011 當除數。','沒有位元改變時，收端要除哪個字串，餘數是多少？',
 '1101000，餘 001|1101001，餘 001|1101001，餘 000','C',
 '接收端直接除收到的 1101001，餘數是 000。非零表示偵測到錯誤，零只能說這次沒偵測到錯誤。','The receiver divides the received bits by 1011. The remainder is 000.',
 ['補零資料只用於傳送端。接收端已收到附加的檢查位元。','001 是傳送端計算的檢查位元。把它放回去會抵消原本的餘數。',''],'選驗算式，再翻轉任一位比較餘數。')
step('Compute R','Data D = 101110. Generator G = 1001. Use modulo-2 division.','Compute the three CRC bits R. Also give the transmitted bit string and the receiver’s remainder if no bits change.',
 ['R (3 bits)','Sent (9 bits)','RX (3 bits)'],['011','101110011','000'],
 '101110000 依序 XOR 100100000、001001000、000010010、000001001，剩 000000011。保留低三位 011。完整字串再除以 1001 餘 000。','R = 011. Send 101110011. The receiver gets remainder 000.',
 ['用 1001 對齊每次最左的 1，保留三位。','完整字串要保留資料的每一位，再接三位 R。','收端用完整傳送字串再除一次。'],'依講義例題填三個固定長度的欄位。','改編')

unit('sw','t5','交換器從哪個埠送出？','親手選出埠，觀察來源學習與 VLAN 的廣播範圍。','16.5 13.41 13.42 13.50 12.45','交換器')
step('B 從埠 2 廣播','交換器只有三個埠，A 接 1、B 接 2、C 接 3，三者同屬一個虛擬區域網路（VLAN）。表是空的。B 廣播詢問 C 的硬體位址。','選出這一幀會送出的所有埠。','埠 1 · A|埠 2 · B|埠 3 · C','AC',
 '交換器從來源學到 B 在 2。這一幀是廣播，會送到同一 VLAN 的其他埠 1 和 3，排除入埠 2。','Learn B on port 2. Flood to ports 1 and 3 only.',
 ['','2 是收到這一幀的埠。把它從廣播範圍移除。',''],'點選所有出埠，再檢查廣播路徑。')
step('C 回覆給 B','剛才 B 從埠 2 廣播，表內已有 B → 2。C 現在從埠 3 單獨回覆 B。','這次新學到哪一筆？從哪裡送出？',
 '學 C → 3，出 2|學 B → 2，出 3|學 C → 3，出 1、2','A',
 '從來源 C 進來的位置學到 C → 3。再查目的 B，已知道它在 2，這次只送到 2。','Learn the source C on port 3. Forward to B on port 2.',
 ['','學習看的是送來這一幀的 C。B 是這次要找的目的。','表中已經有 B 的位置，這一幀又是單獨回覆，不需要送給 A。'],'選出學到的表項與實際出埠。')
step('把 A 移到另一個 VLAN','A 接埠 1，改屬 VLAN 2。B、C 分別接埠 2、3，都留在 VLAN 1。B 再次廣播。','哪些埠會送出這次廣播？','只有埠 1|只有埠 3|埠 1 和 3','B',
 '先限在 VLAN 1 的埠 2、3，再排除入埠 2，只剩 3。VLAN 讓同一台交換器能分成多個廣播範圍。','The broadcast stays in VLAN 1 and leaves only on port 3.',
 ['埠 1 已經在另一個 VLAN，C 仍與 B 在一起。','','排除入埠這一步對了，還要移除不屬於 VLAN 1 的埠。'],'預測廣播範圍，再切換 A 所屬的 VLAN。')
step('Two switches','S1 connects A, B and S2. S2 connects S1 and C. All are in one VLAN. A broadcasts an ARP query for C, C replies, then B sends data to C.','What if A and C are in VLAN 1 and B in VLAN 2? The link between switches carries VLAN 1. There is no router. Select all true statements.',
 'B receives A’s broadcast.|C receives A’s query and can reply to A.|B cannot send a frame directly to C across the VLANs.','BC',
 'A 的廣播經 S1 到 S2，抵達 C。B 在另一個 VLAN，既收不到這次廣播，也不能靠這兩台交換器直接傳給 C。','C can reply within VLAN 1. B needs routing to communicate across VLANs.',
 ['同一台實體交換器可以分成不同廣播範圍。','',''],'依兩台交換器的拓樸，選出所有成立的敘述。','原題')
