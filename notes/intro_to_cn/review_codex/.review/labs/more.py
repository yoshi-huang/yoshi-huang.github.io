from course import step,unit

unit('delay','t8','第二包到底等了多久？','調整第二包抵達路由器的時刻，分開晚出發和在路由器排隊的時間。','2.30 2.31 2.40','封包延遲')
step('第二包晚出發','兩個 1,500 byte 的封包從 0 ms 起緊接送出。第一條線每秒傳 6 百萬位元（6 Mbps），傳播另需 1 ms。1 byte = 8 bits。','第二包的最後一位何時到路由器？',
 '3 ms|4 ms|5 ms','C',
 '每包佔用線路 12,000 ÷ 6,000,000 秒，也就是 2 ms。第二包在 2–4 ms 送上線，最後一位再走 1 ms，於 5 ms 到齊。','Packet 2 finishes transmission at 4 ms and reaches the router at 5 ms.',
 ['3 ms 是第一包到齊。第二包比第一包晚 2 ms 出發。','4 ms 時最後一位剛送上線，還要走到路由器。',''],'選到達時刻，再對照傳送與傳播。')
step('到齊了，出口還忙','路由器收齊整包才開始轉送。第一包在 3 ms 到齊，佔用出口 4 ms。第二包在 5 ms 到齊。忽略處理時間，沒有其他流量。','只算第二包在路由器裡等出口的時間。要等幾 ms？',
 ['排隊時間（ms）'],['2'],
 '出口從 3 忙到 7。第二包到齊才開始等，所以排隊是 7 − 5 = 2 ms。來源端晚出發的 2 ms 不算在這裡。','Queueing delay at the router is 7 − 5 = 2 ms.',
 ['排隊從整包到齊才開始。找出 5 ms 後出口仍忙了多久。'],'填等待時間，再移動第二包到齊的時刻。')
step('出發後還要走一段','第二包在 5 ms 到齊，7 ms 開始由路由器傳送。送上第二條線要 4 ms，最後一位在這條線上移動還要 2 ms。','第二包的最後一位何時抵達終點？',
 '11 ms|13 ms|15 ms','B',
 '7 ms 已經包含排隊。從 7 開始算，傳送到 11，再傳播 2 ms，最後在 13 ms 抵達。','Packet 2 arrives at 7 + 4 + 2 = 13 ms.',
 ['11 ms 剛把最後一位送上線。','', '從 7 ms 開始時已經等完了，不要把這一段再加一次。'],'選抵達時刻，再看出口與終點的時間差。')
step('Two links','Two 1,000-byte packets leave back to back at t = 0 over 4 Mbps and then 2 Mbps. Propagation is 1 ms per link. One store-and-forward router, no other traffic or processing delay.','Find packet 2’s queueing delay at the router, its last-bit arrival time at the destination and the bottleneck rate.',
 ['Queue (ms)','Arrival (ms)','Rate (Mbps)'],['2','12','2'],
 '兩段傳送各需 2、4 ms。第一包佔用出口 3–7 ms，第二包 5 ms 到齊，等 2 ms，於 7 + 4 + 1 = 12 ms 抵達。兩段中較慢的是 2 Mbps。','Packet 2 queues for 2 ms and arrives at 12 ms. The bottleneck rate is 2 Mbps.',
 ['先列第二包到齊、出口空出兩個時刻。','從第二包真正開始轉送的時刻往後算。','長期傳送受較慢的線路限制。'],'自行換算單位，填入三個數值。')

unit('web','t9','字型為什麼多等一趟？','把字型網址移到另一份檔案，觀察請求批次怎麼改變。','3.28 3.29 3.30 16.12','網頁載入')
step('誰先知道字型網址？','網頁主檔 HTML 只寫了兩張圖片和樣式表 CSS 的網址。只有 CSS 寫了字型的網址。沒有快取，也不預先猜網址。','剛讀完 HTML，可以立刻請求哪些檔案？選出全部。',
 '兩張圖片|CSS 樣式表|字型檔','AB',
 'HTML 讓瀏覽器知道兩張圖片與 CSS 的位置。字型要等 CSS 回來，讀到它的網址，才能發出請求。','Only the CSS reveals the font URL. The browser must fetch the CSS first.',
 ['','','找出哪一份檔案含有字型網址。現在它還沒下載。'],'選出已知網址的檔案，再移動字型的引用位置。')
step('一趟可以送幾個請求？','同一台伺服器、無快取，從零建立一條 TCP 連線。每次來回算 1 RTT。已知網址可以連續請求，稱為管線化。只計建連和請求往返。','HTML 指向兩張圖和 CSS，只有 CSS 指向字型。總共幾個 RTT？',
 ['總 RTT 數'],['4'],
 '先用 1 趟建連，再用 1 趟取 HTML。兩張圖和 CSS 可一起請求，用第 3 趟。字型只能用第 4 趟。','TCP setup → HTML → both images and CSS → font. That takes 4 RTTs.',
 ['先畫出建連，再按照網址何時被發現分批。別把字型和 CSS 放在同一批。'],'填總趟數，再比較字型由哪個檔案引用。')
step('如果每次只取一份呢？','同一台伺服器，沒有快取，不平行建連。五份檔案是 HTML、兩張圖、CSS 和字型。每次建連與每次取一份各用 1 RTT，其他時間忽略。','逐份請求時，每份重建連線、共用一條連線各需多少 RTT？',
 '8、5|10、6|10、4','B',
 '每份重建連線要 5 × 2 = 10 趟。共用一條但逐份等回應，要 1 + 5 = 6 趟。','Serial nonpersistent HTTP takes 10 RTTs. Persistent HTTP without pipelining takes 6.',
 ['五份檔案都要算，字型也要下載。','','4 趟要讓已知的多個請求共用一趟。這次要等每份回應。'],'選出兩個總數，再對照三種連線方式。')
step('One HTML page','An HTML file references 10 JPEGs on the same server. No cache or open connection. Each new connection costs one RTT. Ignore DNS, TLS, processing and transmission times. No parallel connections.','Count RTTs for serial nonpersistent HTTP, persistent HTTP without pipelining and persistent HTTP with pipelining, in that order.',
 ['Nonpersistent','Persistent, serial','Pipelined'],['22','12','3'],
 '連 HTML 共 11 份。逐份重建要 22 趟。共用連線逐份等是 1 + 11 = 12。管線化是建連、主檔、十張圖三趟。','The totals are 22, 12 and 3 RTTs. All ten image URLs are known after the HTML arrives.',
 ['把 HTML 本身也算進物件數。','共用連線只建立一次。','十張圖的網址由同一份 HTML 提供。'],'計入主檔，依題目順序填三個總數。','改編')

unit('lpm','t15','比對前綴，哪條規則勝出？','翻動目的位元，把所有匹配與最後出埠分成兩個答案。','16.7 8.23','最長前綴')
step('先列出全部符合的規則','目的位址是 1011。斜線後的數字表示從左比幾位，/0 不限制開頭。表內有 0000/0、1000/1 和 1011/4。','List all matching prefix lengths. 應該寫下哪些長度？',
 '/0|/1|/4','ABC',
 '不限制開頭的 /0 一定符合，1011 以 1 起頭也符合 /1，四位完全一致再符合 /4。要列出 /0、/1、/4。','1011 matches /0, /1 and /4.',
 ['','',''],'選出所有符合的長度，再翻動位元比較。')
step('只選一個出埠','目的 1011 同時符合 0000/0 → 1、1000/1 → 2 和 1011/4 → 3。','Which link wins? 哪個出埠採用最長的匹配？',
 'Link 1|Link 2|Link 3','C',
 '符合的規則裡，/4 指定了最多的位元，所以選 link 3。列出全部匹配和選一個出口是兩個要求。','The /4 rule wins because it is the longest matching prefix. Forward on link 3.',
 ['/0 範圍最廣，還有指定更多位元的匹配。','/1 確實符合，繼續找有沒有指定更多位元的規則。',''],'選勝出的規則，再比較其他目的位址。')
step('最後一位改成 0','同一張表，0000/0 → 1、1000/1 → 2、1011/4 → 3。現在目的位址從 1011 改為 1010。','列出所有符合的長度，再寫實際的出埠。','/0 → link 1|/0、/1 → link 2|/0、/1、/4 → link 3','B',
 '1010 只差最後一位，仍符合 /1，已經不符合 /4。/0 和 /1 之中，選較長的 /1。','1010 matches /0 and /1. The /1 rule wins, so use link 2.',
 ['還要檢查開頭的 1。','','/4 需要四位都相同。比較最後一位。'],'選出完整回答，再翻轉第一位找預設出口。')
step('Three-bit destinations','000–001 → link 1, 010–110 → link 2, 111 → link 3. Use exactly three longest-prefix rules.','Write one pattern per link in order. Use * for each unrestricted bit, e.g. 01*.',
 ['Link 1','Link 2','Link 3'],['00*','***','111'],
 '00* 包含 000、001。111 單獨指定。其餘由 *** 接住，兩條較長的例外會優先。','00* → 1, *** → 2, 111 → 3. The more specific matches override the default.',
 ['找出 000 與 001 共有的開頭。','010 和 110 連第一位都不同。想想哪一條規則可以涵蓋兩個例外。','只有一個目的位址走這個出口。'],'每格輸入三個符號，用星號表示不限制。','改編')
