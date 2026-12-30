"""BrambleBop Momo & Ollie: animated Hindi vertical cartoon.
Hand-drawn vector-style characters with movement, gestures, expressions and scene blocking.
Free Google gTTS Hindi speech + Pillow + FFmpeg; no paid generation service.
"""
import argparse, asyncio, math, subprocess, tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from gtts import gTTS

W,H,FPS=720,1280,10
LINES=[["Narrator","एक सुबह मोमो, ओली और गोलू अपने छोटे से बगीचे में मिले। पिछली रात हुई बारिश के बाद मिट्टी नरम थी और पत्तियों पर चमकती बूँदें थीं। मोमो ने तय किया कि आज वे खाली जगह को रंग-बिरंगे फूलों से भरेंगे।","hi-IN-MadhurNeural","momo"],["Momo","दोस्तों, मेरे पास सूरजमुखी, गुलाब और नीले फूलों के बीज हैं। अगर हम इन्हें सही जगह लगाएंगे तो कुछ दिनों में हमारा बगीचा तितलियों से भर जाएगा। चलो पहले जमीन साफ करते हैं और फिर मिलकर योजना बनाते हैं।","hi-IN-SwaraNeural","momo"],["Golu","मैं मिट्टी खोदने में मदद करूँगा। मेरे मजबूत पंजे हैं, इसलिए मैं कड़ी जमीन को भी नरम कर सकता हूँ। लेकिन हमें पौधों के लिए जगह छोड़नी होगी, वरना बड़े होने पर उनकी जड़ें एक-दूसरे से टकराएँगी।","hi-IN-MadhurNeural","golu"],["Ollie","मैं पेड़ की ऊँची डाल से पूरा बगीचा देख सकता हूँ। यहाँ सुबह धूप आती है और उस कोने में दोपहर को छाया रहती है। सूरजमुखी धूप वाली जगह लगेंगे और छोटे पौधे छाया के पास अच्छे रहेंगे।","hi-IN-MadhurNeural","ollie"],["Narrator","तीनों ने काम बाँट लिया। गोलू ने मिट्टी ढीली की, मोमो ने छोटे गड्ढे बनाए और ओली ने ऊपर से देखकर कतारों की दिशा बताई। हर कोई अपना काम कर रहा था, लेकिन वे एक-दूसरे की मदद भी करते रहे।","hi-IN-MadhurNeural","golu"],["Momo","बीजों को बहुत गहरा नहीं दबाना चाहिए। मैं हर गड्ढे में दो बीज रखूँगी और ऊपर से हल्की मिट्टी डाल दूँगी। फिर थोड़ा पानी देंगे। क्या तुम दोनों तैयार हो? हमारा बगीचा आज से बदलना शुरू होगा!","hi-IN-SwaraNeural","momo"],["Golu","मैंने पानी का छोटा जग भर दिया है। पहले इस कतार को पानी देते हैं, फिर दूसरी कतार को। ध्यान रखना, बहुत ज्यादा पानी डालने से मिट्टी बह सकती है और नन्हे बीज अपनी जगह से बाहर आ सकते हैं।","hi-IN-MadhurNeural","golu"],["Ollie","बहुत अच्छा! पौधों को पानी चाहिए, लेकिन हर पौधे को उसकी जरूरत के अनुसार। रोज मिट्टी देखकर पानी देना चाहिए। अगर मिट्टी पहले से गीली है तो थोड़ा इंतजार करना बेहतर है। प्रकृति हमें धैर्य रखना सिखाती है।","hi-IN-MadhurNeural","ollie"],["Narrator","जब वे आखिरी कतार लगा रहे थे, तभी तेज हवा चली। सूखे पत्ते हवा में घूमने लगे और बीजों की हल्की टोकरी घास पर सरकने लगी। मोमो ने टोकरी पकड़ने की कोशिश की, मगर वह दूर जाने लगी।","hi-IN-MadhurNeural","kite"],["Momo","अरे! हमारी बची हुई बीजों की टोकरी उड़ रही है! गोलू, तुम रास्ता रोकने की कोशिश करो और ओली, ऊपर से देखो कि वह किस तरफ जा रही है। हमें सारे बीज बचाने होंगे, नहीं तो बाकी फूल नहीं लगा पाएँगे।","hi-IN-SwaraNeural","kite"],["Ollie","मैं हवा के साथ उड़कर देखता हूँ। टोकरी बगीचे की सीमा पार करके पुराने पेड़ की तरफ जा रही है। उसके पास एक झाड़ी है। मोमो, तुम वहीं रुको और गोलू को मेरे बताए रास्ते पर आने दो।","hi-IN-MadhurNeural","flight"],["Golu","मैं धीरे-धीरे जा रहा हूँ ताकि टोकरी और दूर न उड़े। रास्ते में गीली मिट्टी है, इसलिए मैं फिसलना नहीं चाहता। अगर हम तीनों अलग-अलग दिशा में भागेंगे तो शायद टोकरी हाथ से निकल जाएगी।","hi-IN-MadhurNeural","golu"],["Narrator","ओली ने अपने चौड़े पंख फैलाए और हवा में आगे बढ़ा। उसने टोकरी को झाड़ी के पास गिरते देखा। वह नीचे उतरा और अपनी चोंच से टोकरी के हैंडल को हल्का सा पकड़कर उसे एक सुरक्षित जगह तक खींच लाया।","hi-IN-MadhurNeural","flight"],["Ollie","मुझे टोकरी मिल गई! लेकिन मैं इसे अकेले वापस नहीं ले जा सकता क्योंकि हवा अभी भी तेज है। गोलू, तुम नीचे से इसे संभालो और मोमो, तुम बीजों के ढक्कन को बंद कर दो ताकि वे गिरें नहीं।","hi-IN-MadhurNeural","ollie"],["Momo","मैंने ढक्कन बंद कर दिया है। अब हम इसे धीरे-धीरे उठाएँगे। पहले गोलू टोकरी पकड़ेगा, ओली रास्ता दिखाएगा और मैं पीछे से देखूँगी कि कोई बीज नीचे तो नहीं गिर रहा। चलो, एक साथ कदम बढ़ाते हैं।","hi-IN-SwaraNeural","rescue"],["Narrator","तीनों टोकरी लेकर लौटे ही थे कि आसमान में काले बादल छा गए। हवा ठंडी हो गई और पहली बारिश की बूँद गोलू की नाक पर गिरी। दोस्तों ने जल्दी से औजार और बीजों को पेड़ के नीचे रख दिया।","hi-IN-MadhurNeural","tree"],["Golu","बारिश तेज होने से पहले हमें मिट्टी के किनारे छोटी नाली बनानी चाहिए। इससे ज्यादा पानी पौधों के ऊपर जमा नहीं होगा। मैं मिट्टी हटाता हूँ और तुम दोनों देखो कि पानी किस तरफ बहना चाहिए।","hi-IN-MadhurNeural","golu"],["Ollie","मैं ऊपर से देख रहा हूँ। बाईं ओर जमीन थोड़ी नीची है, इसलिए पानी उधर आसानी से जा सकता है। नाली को फूलों की कतार से दूर बनाओ, ताकि बीज और छोटी जड़ें सुरक्षित रहें।","hi-IN-MadhurNeural","ollie"],["Momo","मैं छोटे पत्थर लाकर नाली के किनारे रखती हूँ। इससे पानी का रास्ता खुला रहेगा और मिट्टी वापस अंदर नहीं गिरेगी। गोलू, तुम थोड़ा धीरे खोदो। हमें जल्दी जरूर है, लेकिन पौधों को नुकसान नहीं होना चाहिए।","hi-IN-SwaraNeural","rescue"],["Narrator","बारिश कुछ देर तक होती रही। तीनों पेड़ के नीचे बैठकर अपने काम को देखते रहे। पानी नाली से बहता रहा और बीजों वाली कतारें सुरक्षित रहीं। जब बादल हटे तो आसमान में एक बड़ा इंद्रधनुष दिखाई दिया।","hi-IN-MadhurNeural","end"],["Ollie","देखो दोस्तों, इंद्रधनुष के सात रंग कितने सुंदर हैं! लाल, नारंगी, पीला, हरा, नीला, जामुनी और बैंगनी। हम अपने बगीचे में भी अलग-अलग रंगों के फूल लगाएँगे, ताकि हर कोना खुशियों से भर जाए।","hi-IN-MadhurNeural","ollie"],["Momo","मेरे पास अभी कुछ ही रंगों के बीज हैं। क्या हमें पुराने पेड़ के नीचे रखी बीज-पेटी याद है? ओली ने बताया था कि उसमें और भी फूलों के बीज हो सकते हैं। चलो उसे ढूँढते हैं।","hi-IN-SwaraNeural","momo"],["Narrator","तीनों पुराने पेड़ की ओर चले। रास्ते में उन्हें एक छोटी चींटी गीले पत्ते के नीचे फँसी हुई मिली। चींटी बाहर निकलने की कोशिश कर रही थी, लेकिन पत्ता भारी था। दोस्तों ने तुरंत रुककर उसकी मदद करने का फैसला किया।","hi-IN-MadhurNeural","tree"],["Golu","मैं पत्ता धीरे से उठाऊँगा। मोमो, तुम एक सूखी पत्ती पास रख दो ताकि चींटी उस पर चढ़ सके। ओली, ऊपर से देखना कि आसपास कोई और टहनी तो नहीं अटकी है। हमें बहुत सावधानी से काम करना होगा।","hi-IN-MadhurNeural","golu"],["Momo","लो छोटी दोस्त, यह सूखी पत्ती तुम्हारे लिए है। आराम से इस पर चढ़ जाओ। डरने की जरूरत नहीं है, हम तुम्हें चोट नहीं पहुँचाएँगे। हर जीव छोटा हो या बड़ा, उसे सुरक्षित रहने का हक है।","hi-IN-SwaraNeural","rescue"],["Ollie","चींटी अब सुरक्षित है और घास के बीच अपने घर की तरफ जा रही है। मुझे अच्छा लगा कि हमने अपने काम को थोड़ी देर रोककर उसकी मदद की। दया दिखाने के लिए किसी इनाम की जरूरत नहीं होती।","hi-IN-MadhurNeural","ollie"],["Narrator","कुछ कदम आगे उन्हें लकड़ी की एक छोटी पेटी मिली। उसके ढक्कन पर रंगीन फूल बना था। गोलू ने उसे उठाया, लेकिन ढक्कन अटक गया। तीनों ने पेटी को जोर से खींचने के बजाय ध्यान से देखना शुरू किया।","hi-IN-MadhurNeural","tree"],["Golu","ढक्कन के किनारे में सूखी टहनी फँसी है। मैं इसे जोर से नहीं खींचूँगा, वरना लकड़ी टूट सकती है। ओली, तुम अपनी चोंच से टहनी हटाओ और मोमो, तुम पेटी को स्थिर पकड़े रहना।","hi-IN-MadhurNeural","golu"],["Ollie","टहनी हट गई! अब ढक्कन आसानी से खुल रहा है। अंदर गुलाबी, सफेद, नीले और बैंगनी फूलों के बीज हैं। लगता है किसी ने यह पेटी खास तौर पर बगीचा लगाने वालों के लिए रखी थी।","hi-IN-MadhurNeural","ollie"],["Momo","वाह! इतने सारे रंग! अब हमारा बगीचा सचमुच इंद्रधनुष जैसा होगा। हम बीजों को अलग-अलग थैलों में रखेंगे और घर लौटकर हर रंग की अपनी कतार बनाएँगे। लेकिन पहले पेटी को सुरक्षित बंद कर लेते हैं।","hi-IN-SwaraNeural","momo"],["Narrator","वापसी के रास्ते में बारिश का पानी छोटे गड्ढों में जमा था। तीनों ने पत्थरों पर कदम रखकर रास्ता पार किया। गोलू ने पेटी को दोनों पंजों से पकड़ा और मोमो ने आगे बढ़कर सुरक्षित पत्थर चुने।","hi-IN-MadhurNeural","flight"],["Golu","यह पत्थर थोड़ा हिल रहा है। मैं पहले अपना पैर दूसरी तरफ रखूँगा और फिर पेटी आगे बढ़ाऊँगा। हमें जल्दी करने की जरूरत नहीं है। धीरे और ध्यान से चलेंगे तो सारे बीज सुरक्षित बगीचे तक पहुँच जाएँगे।","hi-IN-MadhurNeural","golu"],["Momo","हम पहुँच गए! अब मैं बीजों को रंग के हिसाब से अलग करती हूँ। यह लाल फूलों के लिए, यह नीले फूलों के लिए और यह सफेद फूलों के लिए है। हर कतार के बीच चलने की जगह भी छोड़ेंगे।","hi-IN-SwaraNeural","momo"],["Ollie","मैं ऊपर से देखकर बता रहा हूँ कि कतारें सीधी हैं। सूरजमुखी पीछे लगेंगे ताकि वे छोटे फूलों की धूप न रोकें। बीच में एक पत्थर की पगडंडी रहेगी और किनारे पर तितलियों के लिए खुशबूदार फूल होंगे।","hi-IN-MadhurNeural","ollie"],["Narrator","शाम तक बीज लग गए। तीनों ने थोड़ा पानी दिया, औजार साफ किए और बगीचे के पास एक छोटा पानी का कटोरा रखा ताकि गर्म दिन में पक्षी भी पानी पी सकें। फिर वे अगले दिन की देखभाल की योजना बनाने लगे।","hi-IN-MadhurNeural","end"],["Golu","मैं रोज सुबह पौधों को देखूँगा और मिट्टी सूखी होगी तो पानी दूँगा। मोमो सूखे पत्ते हटाएगी और ओली पेड़ से देखेगा कि कहीं कोई पौधा झुक तो नहीं रहा। हम सब मिलकर इस बगीचे को बड़ा करेंगे।","hi-IN-MadhurNeural","golu"],["Momo","मुझे लगता है हमें पौधों के नाम भी लिखने चाहिए। इससे हम याद रख पाएँगे कि कौन सा बीज कहाँ लगाया था। मैं छोटी लकड़ी की पट्टियों पर नाम लिखूँगी और उन्हें हर कतार के पास लगा दूँगी।","hi-IN-SwaraNeural","momo"],["Ollie","बहुत अच्छा विचार है। पौधों को बढ़ने में समय लगता है, इसलिए हमें हर दिन थोड़ा-थोड़ा ध्यान देना होगा। अगर कोई पत्ती पीली हो जाए तो हम कारण समझेंगे, लेकिन बिना जरूरत पौधे को उखाड़ेंगे नहीं।","hi-IN-MadhurNeural","ollie"],["Narrator","अगली सुबह तीनों फिर बगीचे में आए। मिट्टी से एक छोटा हरा अंकुर बाहर निकला था। मोमो खुशी से उछली, गोलू झुककर देखने लगा और ओली ने अपने पंख खुशी से फड़फड़ाए।","hi-IN-MadhurNeural","momo"],["Momo","देखो! हमारा पहला पौधा निकल आया! कल यहाँ सिर्फ मिट्टी थी और आज एक नन्ही हरी पत्ती दिख रही है। मैं इसे छूऊँगी नहीं। इसे धूप, पानी और थोड़ा समय चाहिए ताकि यह मजबूत बन सके।","hi-IN-SwaraNeural","momo"],["Golu","मैं भी इसे नहीं छुऊँगा। मेरे पंजे बड़े हैं और गलती से यह नन्हा पौधा टूट सकता है। मैं इसके पास छोटी लकड़ी की निशानी लगा देता हूँ ताकि हम चलते समय इस पर पैर न रख दें।","hi-IN-MadhurNeural","golu"],["Ollie","देखभाल का मतलब सिर्फ पानी डालना नहीं है। हमें पौधे के आसपास जगह साफ रखनी है, कीड़ों को ध्यान से देखना है और जरूरत से ज्यादा पानी नहीं देना है। प्रकृति का संतुलन बनाए रखना बहुत जरूरी है।","hi-IN-MadhurNeural","ollie"],["Narrator","दिन बीतते गए। अंकुर बड़े हुए, पत्तियाँ फैलीं और रंग-बिरंगी कलियाँ दिखाई देने लगीं। तितलियाँ फूलों के पास आने लगीं और मधुमक्खियाँ रस लेने लगीं। दोस्तों ने फूलों को तोड़ने के बजाय उन्हें खिलने दिया।","hi-IN-MadhurNeural","end"],["Momo","हमारा बगीचा कितना सुंदर हो गया! अब यहाँ लाल, पीले, नीले और सफेद फूल हैं। मुझे सबसे ज्यादा खुशी इस बात की है कि हमने इसे अपने हाथों से बनाया और हर दिन इसकी देखभाल की।","hi-IN-SwaraNeural","end"],["Golu","मुझे याद है जब तेज हवा आई थी और बीजों की टोकरी उड़ गई थी। अगर हम एक-दूसरे की बात न सुनते तो शायद सारे बीज खो जाते। साथ मिलकर काम करने से मुश्किल काम भी आसान हो जाता है।","hi-IN-MadhurNeural","golu"],["Ollie","और हमने रास्ते में चींटी की मदद भी की। बगीचा सिर्फ हमारे लिए नहीं है। यह तितलियों, मधुमक्खियों, पक्षियों और छोटे जीवों का भी घर बन सकता है। हमें प्रकृति के हर हिस्से का सम्मान करना चाहिए।","hi-IN-MadhurNeural","ollie"],["Narrator","सूरज ढलने लगा तो तीनों दोस्त बगीचे के पास बैठ गए। हवा में फूलों की खुशबू थी, पत्तियाँ धीरे-धीरे हिल रही थीं और आसमान सुनहरा हो गया था। उनका छोटा सा सपना अब रंगीन बगीचे में बदल चुका था।","hi-IN-MadhurNeural","end"],["Momo","कल हम और पौधे लगाएंगे और शायद एक छोटा सा पक्षीघर भी बनाएँगे। लेकिन आज के लिए इतना काफी है। याद रखना दोस्तों, छोटे-छोटे अच्छे काम मिलकर बड़ी खुशियाँ बनाते हैं। फिर मिलेंगे!","hi-IN-SwaraNeural","end"],["Narrator","मोमो, ओली और गोलू ने सीखा कि धैर्य, दया और मिल-जुलकर काम करने से दुनिया और सुंदर बन सकती है। अगर हम प्रकृति का ख्याल रखें, तो प्रकृति भी हमें रंग, खुशियाँ और दोस्ती देती है।","hi-IN-MadhurNeural","end"]]
def font(size):
    for p in ["/usr/share/fonts/truetype/noto/NotoSansDevanagari-Regular.ttf","/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]:
        if Path(p).exists(): return ImageFont.truetype(p,size)
    return ImageFont.load_default()
FONTS={s:font(s) for s in (23,25,27,30,34,40)}
def rr(d,b,r,fill,outline=None,w=2): d.rounded_rectangle(b,radius=r,fill=fill,outline=outline,width=w)
def character(d,kind,x,ground,s=1.0,phase=0.0,speaking=False,action="idle"):
    bob=math.sin(phase*2*math.pi)*7
    if action=="jump": bob-=abs(math.sin(phase*math.pi))*52
    if action=="fly": bob-=95+abs(math.sin(phase*math.pi*2))*25
    y=ground+bob
    walk=math.sin(phase*2*math.pi)
    fur=(239,119,49); dark=(125,58,29); cream=(255,225,190)
    if kind=="Golu":
        # A clearly bear-shaped cub: broad shoulders, round ears, short muzzle,
        # heavy paws, visible toes and a warm oval belly.
        brown=(139,88,54); mid=(166,111,70); dark=(75,43,29)
        cream=(239,207,158); muzzle=(248,225,190)
        step=math.sin(phase*2*math.pi)
        # short sturdy legs and broad feet
        for side in (-1,1):
            fx=x+side*43*s
            lift=max(0,step*side)*8*s if action in ("walk","wave") else 0
            d.rounded_rectangle((fx-24*s,y-58*s-lift,fx+25*s,y+32*s-lift),radius=18*s,fill=mid,outline=dark,width=3)
            d.ellipse((fx-35*s,y+12*s-lift,fx+38*s,y+55*s-lift),fill=brown,outline=dark,width=3)
            for toe in (-1,0,1):
                tx=fx+toe*15*s
                d.arc((tx-10*s,y+25*s-lift,tx+10*s,y+44*s-lift),0,160,fill=cream,width=2)
        # large pear-shaped torso and belly patch
        d.ellipse((x-104*s,y-205*s,x+104*s,y+12*s),fill=brown,outline=dark,width=5)
        d.ellipse((x-65*s,y-166*s,x+65*s,y-22*s),fill=cream,outline=(197,158,112),width=2)
        # soft fur flecks and warm rim highlights for a more dimensional bear
        for n in range(22):
            fx=x+((n*37)%170-85)*s; fy=y-190*s+((n*53)%155)*s
            if abs(fx-x)<96*s:
                d.ellipse((fx,fy,fx+5*s,fy+3*s),fill=(190,137,94))
        d.arc((x-100*s,y-205*s,x+100*s,y+10*s),205,330,fill=(211,158,112),width=max(2,int(4*s)))
        # thick arms with rounded paws; one arm lifts in greeting
        arm=math.sin(phase*2*math.pi)*13
        for side in (-1,1):
            shoulder=(x+side*78*s,y-160*s)
            if action=="wave" and side==-1:
                elbow=(x-124*s,y-205*s+arm); paw=(x-132*s,y-270*s+arm)
            elif action=="hold":
                elbow=(x+side*119*s,y-110*s); paw=(x+side*128*s,y-65*s)
            else:
                elbow=(x+side*119*s,y-112*s+arm); paw=(x+side*116*s,y-60*s+arm)
            d.line((shoulder,elbow,paw),fill=brown,width=max(25,int(39*s)),joint="curve")
            d.ellipse((paw[0]-22*s,paw[1]-20*s,paw[0]+22*s,paw[1]+20*s),fill=mid,outline=dark,width=3)
            for toe in (-1,0,1):
                d.ellipse((paw[0]+toe*10*s-4*s,paw[1]+7*s,paw[0]+toe*10*s+4*s,paw[1]+13*s),fill=cream)
        # oversized round head, unmistakable circular ears
        d.ellipse((x-93*s,y-366*s,x-35*s,y-305*s),fill=mid,outline=dark,width=4)
        d.ellipse((x+35*s,y-366*s,x+93*s,y-305*s),fill=mid,outline=dark,width=4)
        d.ellipse((x-91*s,y-345*s,x+91*s,y-165*s),fill=mid,outline=dark,width=5)
        d.ellipse((x-68*s,y-315*s,x+68*s,y-190*s),fill=brown)
        # eye patches, bright eyes and brows
        for side in (-1,1):
            ex=x+side*34*s
            d.ellipse((ex-23*s,y-294*s,ex+23*s,y-247*s),fill=(255,247,222),outline=dark,width=2)
            d.ellipse((ex-8*s,y-285*s,ex+8*s,y-257*s),fill=(35,27,22))
            d.ellipse((ex-5*s,y-282*s,ex,y-274*s),fill="white")
            d.arc((ex-23*s,y-310*s,ex+18*s,y-286*s),190,330,fill=dark,width=4)
        # protruding cream muzzle and dark rounded nose
        d.ellipse((x-43*s,y-245*s,x+43*s,y-197*s),fill=muzzle,outline=dark,width=2)
        d.ellipse((x-14*s,y-239*s,x+14*s,y-220*s),fill=dark)
        d.line((x,y-220*s,x,y-207*s),fill=dark,width=2)
        if speaking: d.ellipse((x-13*s,y-207*s,x+13*s,y-187*s),fill=(91,35,35),outline=dark,width=2)
        else: d.arc((x-16*s,y-211*s,x+16*s,y-190*s),0,180,fill=dark,width=3)
        # small cheek highlights
        d.ellipse((x-68*s,y-237*s,x-48*s,y-224*s),fill=(218,143,112))
        d.ellipse((x+48*s,y-237*s,x+68*s,y-224*s),fill=(218,143,112))
    elif kind=="Momo":
        # fluffy tail, body, swinging arms and stepping feet
        d.ellipse((x+35*s,y-145*s,x+190*s,y-45*s),fill=fur,outline=dark,width=4)
        d.ellipse((x+135*s,y-125*s,x+195*s,y-55*s),fill=cream,outline=dark,width=2)
        rr(d,(x-68*s,y-178*s,x+68*s,y+4*s),38*s,fur,dark,4)
        d.ellipse((x-43*s,y-160*s,x+43*s,y-62*s),fill=cream)
        # layered warm highlights and fine fur strokes on the fox coat
        d.arc((x-66*s,y-178*s,x+68*s,y+4*s),195,305,fill=(255,177,93),width=max(3,int(6*s)))
        for n in range(16):
            fx=x-52*s+(n*29%105)*s; fy=y-165*s+(n*41%115)*s
            d.line((fx,fy,fx+7*s,fy-5*s),fill=(220,98,39),width=max(1,int(2*s)))
        # feet move opposite each other while walking
        for side in (-1,1):
            lift=max(0,walk*side)*22*s
            fx=x+side*36*s
            d.line((fx,y-10*s,fx+side*walk*13*s,y+45*s-lift),fill=dark,width=max(7,int(12*s)))
            d.ellipse((fx-17*s+side*walk*13*s,y+32*s-lift,fx+19*s+side*walk*13*s,y+53*s-lift),fill=(255,220,180),outline=dark,width=2)
        # arms wave, reach or hang
        arm=math.sin(phase*2*math.pi+0.8)*22
        for side in (-1,1):
            shoulder=(x+side*57*s,y-135*s)
            if action in ("reach","catch") and side==1:
                elbow=(x+side*105*s,y-220*s); hand=(x+side*145*s,y-265*s)
            elif action=="wave":
                elbow=(x+side*95*s,y-190*s+arm); hand=(x+side*110*s,y-250*s+arm)
            else:
                elbow=(x+side*92*s,y-95*s+arm); hand=(x+side*102*s,y-55*s+arm)
            d.line((shoulder,elbow,hand),fill=fur,width=max(10,int(22*s)),joint="curve")
            d.ellipse((hand[0]-12*s,hand[1]-12*s,hand[0]+12*s,hand[1]+12*s),fill=cream,outline=dark,width=2)
        # head and ears
        d.polygon([(x-70*s,y-250*s),(x-98*s,y-390*s),(x-8*s,y-310*s)],fill=fur,outline=dark)
        d.polygon([(x+8*s,y-310*s),(x+98*s,y-390*s),(x+70*s,y-250*s)],fill=fur,outline=dark)
        d.polygon([(x-72*s,y-285*s),(x-80*s,y-355*s),(x-30*s,y-300*s)],fill=(255,190,170))
        d.polygon([(x+30*s,y-300*s),(x+80*s,y-355*s),(x+72*s,y-285*s)],fill=(255,190,170))
        d.ellipse((x-87*s,y-330*s,x+87*s,y-160*s),fill=fur,outline=dark,width=4)
        d.ellipse((x-59*s,y-270*s,x+59*s,y-185*s),fill=cream)
        blink=(int(phase*8)%17==0)
        for ex in (x-33*s,x+33*s):
            if blink: d.line((ex-9*s,y-285*s,ex+9*s,y-285*s),fill=dark,width=4)
            else:
                d.ellipse((ex-10*s,y-298*s,ex+10*s,y-270*s),fill=(255,255,255))
                d.ellipse((ex-5*s,y-291*s,ex+6*s,y-274*s),fill=(38,40,48))
                d.ellipse((ex-3*s,y-289*s,ex,y-284*s),fill="white")
        d.ellipse((x-11*s,y-245*s,x+11*s,y-230*s),fill=(70,35,35))
        if speaking: d.ellipse((x-14*s,y-222*s,x+14*s,y-194*s),fill=(105,35,45),outline=dark,width=2)
        else: d.arc((x-22*s,y-225*s,x+22*s,y-195*s),5,175,fill=dark,width=3)
        # tiny cheek blush
        d.ellipse((x-67*s,y-235*s,x-43*s,y-220*s),fill=(247,160,145))
        d.ellipse((x+43*s,y-235*s,x+67*s,y-220*s),fill=(247,160,145))
    else:
        brown=(139,91,60); dark=(70,43,31); belly=(242,225,194)
        wing=math.sin(phase*2*math.pi)*28
        # feet and round body
        d.ellipse((x-75*s,y-185*s,x+75*s,y+8*s),fill=brown,outline=dark,width=4)
        d.ellipse((x-49*s,y-150*s,x+49*s,y-28*s),fill=belly)
        # layered feather scallops and belly feather grooves
        for side in (-1,1):
            for n in range(4):
                yy=y-165*s+n*24*s
                xx=x+side*(52+int(n*4))*s
                d.arc((xx-20*s,yy-15*s,xx+20*s,yy+18*s),15,160,fill=(177,129,92),width=3)
        for n in range(4):
            yy=y-135*s+n*25*s
            d.arc((x-25*s,yy-10*s,x+25*s,yy+20*s),10,170,fill=(211,194,159),width=2)
        for side in (-1,1):
            fx=x+side*37*s
            d.line((fx,y-3*s,fx+side*10*s,y+39*s),fill=(235,164,38),width=9)
        # articulated wings: broad feathered silhouettes open fully in flight
        flap=math.sin(phase*2*math.pi)
        spread=1.0 if action=="fly" else (0.48 if action=="wave" else 0.30)
        for side in (-1,1):
            sh=(x+side*48*s,y-150*s)
            lift=flap*48*s if action=="fly" else flap*17*s
            tip=(x+side*(155*spread)*s,y-215*s-lift)
            elbow=(x+side*(112*spread)*s,y-105*s-lift*.55)
            low=(x+side*(125*spread)*s,y-42*s-lift*.25)
            pts=[sh,elbow,tip,(x+side*132*spread*s,y-185*s-lift),(x+side*116*spread*s,y-150*s-lift*.4),low,(x+side*78*spread*s,y-78*s)]
            d.polygon(pts,fill=(116,72,50),outline=dark)
            d.line((sh,tip),fill=(181,132,91),width=max(3,int(5*s)))
            for feather in range(4):
                fx=x+side*(105+feather*10)*spread*s
                fy=y-(170-feather*17)*s-lift*(.7-feather*.1)
                d.line((x+side*62*s,y-112*s,fx,fy),fill=(190,143,99),width=max(2,int(3*s)))
            d.ellipse((sh[0]-12*s,sh[1]-10*s,sh[0]+12*s,sh[1]+10*s),fill=(147,96,65),outline=dark,width=2)
        # head and ear tufts
        d.ellipse((x-88*s,y-335*s,x+88*s,y-155*s),fill=brown,outline=dark,width=4)
        d.polygon([(x-65*s,y-300*s),(x-92*s,y-380*s),(x-15*s,y-330*s)],fill=brown,outline=dark)
        d.polygon([(x+15*s,y-330*s),(x+92*s,y-380*s),(x+65*s,y-300*s)],fill=brown,outline=dark)
        d.ellipse((x-60*s,y-280*s,x+60*s,y-180*s),fill=belly)
        for ex in (x-32*s,x+32*s):
            d.ellipse((ex-25*s,y-290*s,ex+25*s,y-238*s),fill=(255,255,245),outline=dark,width=3)
            d.ellipse((ex-8*s,y-279*s,ex+8*s,y-250*s),fill=(30,25,20))
            d.ellipse((ex-4*s,y-277*s,ex+1*s,y-270*s),fill="white")
        # expressive grumpy eyebrows soften during reassuring line
        brow_y=-300 if not speaking else -305
        d.line((x-58*s,y+brow_y*s,x-8*s,y+(brow_y+13)*s),fill=dark,width=7)
        d.line((x+8*s,y+(brow_y+13)*s,x+58*s,y+brow_y*s),fill=dark,width=7)
        d.polygon([(x-13*s,y-230*s),(x+13*s,y-230*s),(x,y-210*s)],fill=(245,166,35),outline=dark)
        if speaking: d.ellipse((x-12*s,y-204*s,x+12*s,y-180*s),fill=(75,30,25))
        else: d.arc((x-14*s,y-202*s,x+14*s,y-181*s),0,180,fill=dark,width=3)
def draw_kite(d,x,y,phase,scale=1.0,taut=False):
    # Bright diamond kite with fabric panels, bamboo spars, bow knots and a long ribbon tail.
    x=float(x); y=float(y); q=scale
    d.polygon([(x,y-55*q),(x+46*q,y),(x,y+55*q),(x-46*q,y)],fill=(235,45,83),outline=(103,27,50))
    d.polygon([(x,y-48*q),(x+38*q,y),(x,y+48*q)],fill=(255,145,70))
    d.polygon([(x,y+48*q),(x-38*q,y),(x,y-48*q)],fill=(255,220,78))
    d.line((x,y-54*q,x,y+54*q),fill=(255,247,220),width=max(2,int(4*q)))
    d.line((x-44*q,y,x+44*q,y),fill=(255,247,220),width=max(2,int(4*q)))
    d.ellipse((x-5*q,y-5*q,x+5*q,y+5*q),fill=(255,255,255))
    d.line((x,y+54*q,x-7*q,y+91*q),fill=(74,53,42),width=max(2,int(3*q)))
    for n in range(5):
        sway=math.sin(phase*2*math.pi+n*.8)*12*q
        tx=x-7*q+sway; ty=y+(95+n*27)*q
        d.polygon([(tx,ty),(tx-12*q,ty+12*q),(tx+7*q,ty+22*q)],fill=[(255,90,120),(255,224,85),(70,190,230),(255,255,245),(255,90,120)][n])
    if taut:
        d.line((x,y+55*q,x-20*q,y+104*q),fill=(68,49,40),width=3)
def draw_ladder(d,phase,x=430,base=905,top=405):
    # Two wooden rails, visible rung spacing, grain and metal foot caps.
    dx=(top-base)*.16
    left0=x; right0=x+54; left1=x+dx; right1=x+54+dx
    d.line((left0,base,left1,top),fill=(111,68,39),width=18)
    d.line((right0,base,right1,top),fill=(111,68,39),width=18)
    d.line((left0+3,base,left1+3,top),fill=(190,137,79),width=4)
    d.line((right0+3,base,right1+3,top),fill=(190,137,79),width=4)
    for n in range(1,8):
        t=n/8; yy=base+(top-base)*t
        lx=left0+(left1-left0)*t; rx=right0+(right1-right0)*t
        d.line((lx,yy,rx,yy),fill=(205,157,98),width=10)
        d.line((lx+3,yy-2,rx-3,yy-2),fill=(235,194,131),width=2)
    d.rectangle((left0-12,base-4,left0+12,base+5),fill=(90,95,100))
    d.rectangle((right0-12,base-4,right0+12,base+5),fill=(90,95,100))

def balloon(d,x,y,phase,scale=1):
    sway=math.sin(phase*2*math.pi)*10
    x+=sway
    d.line((x,y+40*scale,x-15*scale,y+170*scale),fill=(70,65,75),width=3)
    d.ellipse((x-43*scale,y-48*scale,x+43*scale,y+48*scale),fill=(236,43,60),outline=(145,20,35),width=4)
    d.ellipse((x-23*scale,y-32*scale,x-7*scale,y-15*scale),fill=(255,180,185))
    d.polygon([(x-9*scale,y+45*scale),(x+9*scale,y+45*scale),(x,y+60*scale)],fill=(190,30,45))
def background(d,scene,phase):
    # Layered, gently moving garden environment with foreground detail and parallax.
    sky_top=(103,190,239); sky_low=(211,238,249)
    for yy in range(H):
        t=yy/H
        col=tuple(int(sky_top[i]*(1-t)+sky_low[i]*t) for i in range(3))
        d.line((0,yy,W,yy),fill=col)
    # warm sun glow and sun rays
    for rad,alpha in [(94,18),(76,28),(58,45)]:
        d.ellipse((570-rad,92-rad,570+rad,92+rad),fill=(255,239,163))
    d.ellipse((585,62,655,132),fill=(255,224,105),outline=(255,247,195),width=4)
    for a in range(0,360,30):
        ang=math.radians(a); x1=620+math.cos(ang)*48; y1=97+math.sin(ang)*48
        x2=620+math.cos(ang)*67; y2=97+math.sin(ang)*67
        d.line((x1,y1,x2,y2),fill=(255,235,155),width=3)
    # clouds drift at different speeds for a subtle parallax effect
    for idx,(cx,cy,r,speed) in enumerate([(95,180,1.0,1),(385,275,.72,-1),(660,205,.58,1),(265,110,.48,-1)]):
        xx=(cx+int((22+idx*7)*math.sin(phase*2*math.pi*speed+idx)))%820-50
        d.ellipse((xx-65*r,cy-18*r,xx+8*r,cy+35*r),fill=(255,255,255))
        d.ellipse((xx-30*r,cy-48*r,xx+48*r,cy+35*r),fill=(255,255,255))
        d.ellipse((xx+10*r,cy-25*r,xx+85*r,cy+35*r),fill=(255,255,255))
        d.line((xx-35*r,cy+30*r,xx+55*r,cy+30*r),fill=(232,245,250),width=2)
    # distant blue-green mountain silhouettes
    d.polygon([(0,610),(105,420),(195,555),(300,390),(430,575),(555,430),(720,600),(720,900),(0,900)],fill=(151,198,183))
    d.polygon([(0,665),(150,505),(255,635),(390,485),(525,640),(650,500),(720,590),(720,920),(0,920)],fill=(119,181,135))
    # rolling meadow and layered grass bands
    d.ellipse((-210,555,480,1120),fill=(145,207,126))
    d.ellipse((245,555,940,1110),fill=(113,193,111))
    d.rectangle((0,825,W,H),fill=(95,174,85))
    d.polygon([(0,930),(160,860),(320,930),(480,865),(720,920),(720,1280),(0,1280)],fill=(108,185,91))
    # distant wooden fence, posts and rails
    for xx in range(-10,760,92):
        d.rectangle((xx,695,xx+13,850),fill=(174,125,77),outline=(117,78,49),width=2)
        d.polygon([(xx-3,700),(xx+6,681),(xx+16,700)],fill=(192,145,91))
    d.rectangle((0,730,720,746),fill=(184,135,86),outline=(125,84,53),width=2)
    d.rectangle((0,790,720,805),fill=(184,135,86),outline=(125,84,53),width=2)
    # winding stone path, individual stones and highlights
    d.polygon([(230,1280),(500,1280),(424,830),(318,830)],fill=(210,190,153))
    for n in range(8):
        yy=865+n*55; half=35+n*8
        d.ellipse((360-half,yy,360+half,yy+18),fill=(225,208,177),outline=(188,165,127),width=2)
    # left tree: visible trunk grain, branching limbs and layered foliage
    d.polygon([(34,900),(44,590),(20,420),(60,395),(92,600),(106,900)],fill=(126,79,49),outline=(88,54,35))
    d.line((62,850,61,600,30,465),fill=(169,116,75),width=7)
    d.line((72,660,112,535),fill=(169,116,75),width=6)
    for bx,by,br in [(35,405,105),(112,440,100),(18,500,84),(112,340,88),(55,315,90),(165,405,70)]:
        d.ellipse((bx-br/2,by-br/2,bx+br/2,by+br/2),fill=(48,139,72),outline=(38,111,59),width=3)
    # right-side rescue tree; trunk and branch are deliberately visible behind kite
    d.polygon([(610,910),(626,600),(600,380),(640,365),(675,600),(690,910)],fill=(119,73,45),outline=(79,47,30))
    d.line((640,690,625,505,548,405),fill=(151,99,61),width=13)
    d.line((644,600,695,475),fill=(151,99,61),width=10)
    d.line((635,810,650,570),fill=(174,120,77),width=5)
    # canopy clusters around the branch
    for bx,by,br in [(555,375,90),(625,330,105),(690,395,92),(570,470,76),(675,485,82),(630,260,82)]:
        d.ellipse((bx-br/2,by-br/2,bx+br/2,by+br/2),fill=(48,135,68),outline=(35,105,54),width=3)
    # leaf highlights and small clusters make the canopy read as foliage, not blobs
    for n in range(34):
        xx=(n*47+int(phase*32))%720; yy=300+(n*31)%220
        if xx>505:
            d.ellipse((xx,yy,xx+13,yy+7),fill=(91,169,82))
    # flower beds, varied stems, petals and leaves in foreground
    for i,xx in enumerate(range(18,710,58)):
        base=900+(i%3)*22
        d.ellipse((xx,base,xx+64,base+65),fill=(49,135,66),outline=(39,111,55),width=2)
        for j in range(2):
            fx=xx+18+j*25; fy=base+8+(j%2)*18
            d.line((fx,fy+8,fx-5,fy+31),fill=(38,112,57),width=3)
            d.ellipse((fx-13,fy-5,fx-2,fy+7),fill=(255,210,75))
            d.ellipse((fx+1,fy-5,fx+12,fy+7),fill=(255,210,75))
            d.ellipse((fx-5,fy-12,fx+6,fy),fill=(255,235,135))
            d.ellipse((fx-5,fy+1,fx+6,fy+13),fill=(255,235,135))
            d.ellipse((fx-3,fy-3,fx+4,fy+5),fill=(190,93,53))
    # drifting butterfly and a few grass blades in front
    fx=140+int(38*math.sin(phase*2*math.pi))
    d.ellipse((fx-16,620,fx,640),fill=(255,177,73),outline=(165,93,48),width=2)
    d.ellipse((fx,620,fx+16,640),fill=(255,177,73),outline=(165,93,48),width=2)
    d.line((fx,638,fx,660),fill=(55,55,55),width=2)
    for xx in range(0,720,34):
        d.line((xx,1280,xx-8,1248),fill=(53,135,63),width=3)

def frame(path,speaker,scene,caption,p,mouth):
    im=Image.new("RGB",(W,H)); d=ImageDraw.Draw(im)
    background(d,scene,p)
    # The kite is visible from the very first shot, then flies, snags, and is recovered.
    if scene=="momo":
        kx=310+int(12*math.sin(p*2*math.pi)); ky=510
        draw_kite(d,kx,ky,p,.78)
        d.line((300,820,kx,ky+52),fill=(75,58,48),width=3)
    elif scene=="kite":
        kx=350+int(280*p); ky=430-int(190*p)
        draw_kite(d,kx,ky,p,.95)
        d.line((mx if "mx" in locals() else 270,650,kx,ky+52),fill=(75,58,48),width=3)
    elif scene=="flight":
        draw_kite(d,570-int(110*p),210+int(60*math.sin(p*math.pi)),p,.85)
    elif scene in ("tree","golu"):
        draw_kite(d,570,390,p,1.0,True)
        d.line((570,445,545,445,530,414),fill=(62,48,44),width=3)
        d.arc((520,390,565,438),190,350,fill=(255,238,196),width=4)
    elif scene=="rescue":
        if speaker=="Momo":
            draw_kite(d,340-int(12*p),540- int(25*math.sin(p*math.pi)),p,.9)
        else:
            # As the friends pull together, the kite visibly comes free of the branch.
            kx=570-int(210*p); ky=390+int(150*p)
            draw_kite(d,kx,ky,p,.95)
            d.line((kx,ky+54,kx+35,ky+85),fill=(68,49,40),width=3)
    elif scene=="end":
        draw_kite(d,205+int(125*p),500-int(18*math.sin(p*math.pi)),p,.82)
    mx=190; mg=875; ox=520; og=875; gx=520; gg=875
    show_momo=True; show_ollie=scene in ("ollie","flight","tree","golu","rescue","end")
    show_golu=scene in ("golu","rescue","end")
    ma="idle"; oa="idle"; ga="idle"
    if scene=="momo":
        mx=220+int(18*math.sin(p*2*math.pi)); ma="wave" if speaker=="Momo" else "idle"
    elif scene=="kite":
        mx=205+int(70*p); ma="reach"
        for n in range(6):
            xx=100+n*23+int(18*math.sin(p*9+n)); yy=400+n*45
            d.arc((xx,yy,xx+40,yy+22),190,330,fill=(255,255,255),width=4)
    elif scene=="ollie":
        mx=225; ox=535; oa="wave"
    elif scene=="flight":
        mx=185; ox=360+int(160*p); og=520-int(260*math.sin(p*math.pi/2)); oa="fly"
        for n in range(7):
            yy=300+n*55; xx=(int(40+n*93-260*p))%700
            d.line((xx,yy,xx+70,yy-18),fill=(245,255,255),width=5)
    elif scene=="tree":
        mx=190; ox=500; og=620; oa="point"
    elif scene=="golu":
        mx=185; ox=520; gx=390+int(35*p); ga="hold"
        draw_ladder(d,p,x=455-int(12*p))
    elif scene=="rescue":
        mx=235; ox=480; gx=625; ga="hold"; oa="point"; ma="reach"
        draw_ladder(d,p,x=455)
        # Ollie leans and points; Momo reaches for the freed kite; Golu braces the ladder.
    elif scene=="end":
        mx=150+int(110*p); ox=350+int(110*p); gx=555+int(95*p)
        ma=oa=ga="walk"
    if show_momo: d.ellipse((mx-80,875,mx+80,905),fill=(75,145,78))
    if show_ollie and scene!="flight": d.ellipse((ox-70,875,ox+70,905),fill=(75,145,78))
    if show_golu: d.ellipse((gx-85,875,gx+85,905),fill=(75,145,78))
    if show_momo: character(d,"Momo",mx,mg,1.0,p,mouth and speaker=="Momo",ma)
    if show_ollie: character(d,"Ollie",ox,og,.92,p,mouth and speaker=="Ollie",oa)
    if show_golu: character(d,"Golu",gx,gg,1.05,p,mouth and speaker=="Golu",ga)
    # Subtle foreground wind/grass movement gives the scene life.
    for n in range(12):
        xx=(n*67+int(p*55))%720; yy=960+(n%3)*65
        d.line((xx,yy,xx+14,yy-9),fill=(72,145,68),width=3)
    rr(d,(24,24,696,105),22,(255,255,255),(72,103,138),3)
    d.text((48,43),"मोमो और दोस्तों की पतंग बचाओ!",font=FONTS[30],fill=(48,64,100))
    rr(d,(26,1030,694,1245),30,(255,255,255),(65,96,132),4)
    label={"Momo":"मोमो 🦊","Ollie":"ओली 🦉","Golu":"गोलू 🐻","Narrator":"कहानी सुनिए"}.get(speaker,"कहानी सुनिए")
    d.text((52,1050),label,font=FONTS[25],fill=(118,65,145))
    words=caption.split(); rows=[]; row=""
    for word in words:
        trial=(row+" "+word).strip()
        if d.textbbox((0,0),trial,font=FONTS[30])[2]>610 and row:
            rows.append(row); row=word
        else: row=trial
    if row: rows.append(row)
    for j,line in enumerate(rows[:3]): d.text((52,1092+j*42),line,font=FONTS[30],fill=(38,48,68))
    im.save(path)

async def tts(text,path,voice):
    # Google gTTS is used as the free Hindi speech backend. Run the blocking
    # network request in a worker thread so the render loop stays responsive.
    last=None
    for attempt,wait in enumerate((4,10,20,35),start=1):
        try:
            if path.exists(): path.unlink()
            speaker=gTTS(text=text,lang="hi",tld="co.in",slow=False)
            await asyncio.to_thread(speaker.save,str(path))
            if path.exists() and path.stat().st_size>1000:
                await asyncio.sleep(1.0)
                return
            last=RuntimeError("gTTS returned an empty or incomplete audio file")
        except Exception as e:
            last=e
        if path.exists(): path.unlink()
        if attempt<4:
            print(f"TTS_RETRY backend=gTTS attempt={attempt}/4 wait={wait}s error={last}",flush=True)
            await asyncio.sleep(wait)
    raise RuntimeError(f"Google gTTS failed after 4 attempts: {last}")

def run(cmd): subprocess.run(cmd,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--output",required=True); a=ap.parse_args()
    out=Path(a.output); out.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory() as t:
        td=Path(t); clips=[]
        for i,(speaker,line,voice,scene) in enumerate(LINES):
            audio=td/f"line{i}.mp3"; asyncio.run(tts(line,audio,voice))
            dur=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","default=nw=1:nk=1",str(audio)],text=True).strip())+0.65
            frames=td/f"frames{i}"; frames.mkdir()
            count=max(1,int(dur*FPS))
            for k in range(count):
                p=k/max(1,count-1)
                frame(frames/f"{k:05d}.png",speaker,scene,line,p,(k//4)%2==0 and speaker!="Narrator")
            silent=td/f"silent{i}.mp4"
            run(["ffmpeg","-y","-framerate",str(FPS),"-i",str(frames/"%05d.png"),"-c:v","libx264","-preset","veryfast","-pix_fmt","yuv420p",str(silent)])
            clip=td/f"clip{i}.mp4"
            run(["ffmpeg","-y","-i",str(silent),"-i",str(audio),"-c:v","copy","-c:a","aac","-b:a","160k","-shortest",str(clip)])
            clips.append(clip)
        concat=td/"list.txt"; concat.write_text("".join(f"file '{p.as_posix()}'\n" for p in clips),encoding="utf-8")
        # Soft original two-tone ambience; keep dialogue clearly in front.
        run(["ffmpeg","-y","-f","concat","-safe","0","-i",str(concat),"-f","lavfi","-i","sine=frequency=330:sample_rate=44100","-filter_complex","[1:a]volume=0.012[bg];[0:a][bg]amix=inputs=2:duration=first:dropout_transition=2[a]","-map","0:v","-map","[a]","-vf","scale=1080:1920:flags=lanczos","-r","30","-c:v","libx264","-preset","slow","-b:v","380k","-maxrate","450k","-bufsize","900k","-c:a","aac","-b:a","64k","-movflags","+faststart",str(out)])
    total=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","default=nw=1:nk=1",str(out)],text=True).strip())
    print(f"VIDEO_CREATED={out} DURATION_SECONDS={total:.1f}")
    if total < 540: raise RuntimeError(f"Episode under 9 minutes: {total:.1f}s")
if __name__=="__main__": main()
