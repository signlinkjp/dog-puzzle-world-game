window.BREEDS = [
 ['柴犬','Shiba Inu','JP','日本','Japan','小型','Small','赤・黒褐色・胡麻など','Red, black and tan, sesame','立ち耳と巻き尾','Upright ears and a curled tail','日本で小動物や鳥の狩猟に使われてきました。','Historically used to hunt small game and birds in Japan.','頬や胸などに出る白っぽい毛を「裏白」と呼びます。','The pale markings around the cheeks and chest are called urajiro.',257,5],
 ['秋田犬','Akita','JP','日本','Japan','大型','Large','赤・白・虎毛など','Red, white, brindle','厚い毛と大きな巻き尾','Thick coat and a large curled tail','秋田地方の猟犬にルーツがあります。','Its roots lie in hunting dogs from Akita, Japan.','厚い被毛は上毛と下毛の二層です。','The thick coat has an outer layer and an undercoat.',255,5],
 ['チワワ','Chihuahua','MX','メキシコ','Mexico','超小型','Toy','フォーンなど多彩','Fawn and many other colors','丸い頭と大きな耳','Rounded head and large ears','メキシコのチワワ州にちなんだ名前です。','Named for the Mexican state of Chihuahua.','短毛と長毛のタイプがあります。','There are smooth-coated and long-coated varieties.',218,9],
 ['トイプードル','Toy Poodle','FR','フランス','France','超小型','Toy','茶・黒・白・フォーンなど','Brown, black, white, fawn','密にカールした毛','Dense, curly coat','プードルの祖先は水鳥の猟で活躍しました。','Poodle ancestors were used in waterfowl hunting.','トイはプードルの大きさ区分のひとつです。','Toy is one of the Poodle size varieties.',172,9],
 ['ポメラニアン','Pomeranian','DE','ドイツ','Germany','超小型','Toy','オレンジ・黒・白など','Orange, black, white','ふさふさの襟毛と尾','Fluffy ruff and plumed tail','FCIではジャーマン・スピッツの一種です。','The FCI classifies it as a variety of German Spitz.','首の周りの毛がえりのように広がります。','The fur around the neck forms a conspicuous ruff.',97,5],
 ['ダックスフンド','Dachshund','DE','ドイツ','Germany','小型','Small','赤・黒褐色など','Red, black and tan','長い胴と短い脚','Long body and short legs','ドイツで地中の穴に入る猟に使われました。','Developed in Germany for hunting below ground.','短毛・長毛・ワイヤーの毛質があります。','The coat can be smooth, long, or wire-haired.',148,4],
 ['ウェルシュ・コーギー','Pembroke Welsh Corgi','GB','英国（ウェールズ）','United Kingdom (Wales)','小型','Small','赤・セーブル・黒褐色など','Red, sable, black and tan','低い体高と大きな立ち耳','Low body and large upright ears','ウェールズの農場で牛を追う仕事をしました。','Worked as cattle herders on Welsh farms.','このゲームのコーギーはペンブロークです。','The Corgi in this game is the Pembroke variety.',39,1],
 ['フレンチブルドッグ','French Bulldog','FR','フランス','France','小型','Small','フォーン・ブリンドルなど','Fawn, brindle','短い鼻先とコウモリ耳','Short muzzle and bat ears','19世紀後半のパリで発展しました。','The breed developed in Paris in the late 1800s.','特徴的な立ち耳は「コウモリ耳」と呼ばれます。','The distinctive upright ears are known as bat ears.',101,9],
 ['シベリアンハスキー','Siberian Husky','US','米国（犬種標準）','United States (breed standard)','中型','Medium','黒・灰・赤・白など','Black, gray, red, white','厚い被毛と立ち耳','Thick coat and upright ears','シベリアのそり犬にルーツがあり、FCIの原産国表記は米国です。','It has roots in Siberian sled dogs; the FCI lists the United States as country of origin.','目の色には茶や青があり、左右で違う場合もあります。','Eyes may be brown or blue, and can differ from each other.',270,5],
 ['ゴールデンレトリバー','Golden Retriever','GB','英国（スコットランド）','United Kingdom (Scotland)','大型','Large','金色・クリーム系','Golden and cream shades','飾り毛と垂れ耳','Feathered coat and drop ears','スコットランドで獲物を持ち帰る猟犬として発展しました。','Developed in Scotland as a hunting retriever.','レトリバーは獲物を回収する役割から来た呼び名です。','The name retriever refers to bringing back game.',111,8],
 ['ダルメシアン','Dalmatian','HR','クロアチア','Croatia','中〜大型','Medium to large','白地に黒または茶の斑点','White with black or liver spots','丸い斑点と長い脚','Round spots and long legs','馬車に付き添う犬としても知られてきました。','Historically known for running alongside carriages.','斑点は生まれた後に目立ってきます。','The spots become visible after birth.',153,6],
 ['ビーグル','Beagle','GB','英国','United Kingdom','小型','Small','トライカラーなど','Tricolor and other hound colors','長い垂れ耳と尾の白い先','Long drop ears and a white tail tip','英国で小動物の足跡を追う猟犬として発展しました。','Developed in Britain as a scent hound for small game.','鼻でにおいを追うタイプの猟犬です。','It is a scenthound, using its nose to follow a trail.',161,6],
].map(([ja,en,code,cja,cen,sja,sen,coja,coen,tja,ten,hja,hen,fja,fen,number,group])=>({
  name:[ja,en],flag:String.fromCodePoint(...Array.from(code,c=>127397+c.charCodeAt(0))), country:[cja,cen], size:[sja,sen],
  coat:[coja,coen], trait:[tja,ten], history:[hja,hen], fact:[fja,fen],
  source:'https://www.fci.be/Nomenclature/Standards/'+String(number).padStart(3,'0')+'g'+String(group).padStart(2,'0')+'-en.pdf'
}));
const breedMetrics=[
 ['34–42 cm','7.7–10.4 kg','shiba-inu'],['58–70 cm','25–34 kg','japanese-akitainu'],['13–20 cm','≤2.7 kg','chihuahua'],
 ['≤25 cm','1.8–2.7 kg','poodle-toy'],['15–18 cm','1.4–3.2 kg','pomeranian'],['13–23 cm','≤5 kg / 7.3–14.5 kg','dachshund'],
 ['25–30 cm','≤13.6 kg','pembroke-welsh-corgi'],['28–33 cm','<12.7 kg','french-bulldog'],['51–60 cm','15.9–27.2 kg','siberian-husky'],
 ['55–61 cm','24.9–34 kg','golden-retriever'],['48–61 cm','20.4–31.8 kg','dalmatian'],['≤38 cm','<9.1 kg / 9.1–13.6 kg','beagle']
];
const traditionalWork=[
 ['小動物や鳥の猟','Hunting small game and birds'],['大型獣の猟','Hunting large game'],['伴侶犬','Companion dog'],
 ['伴侶犬（祖先は水鳥猟）','Companion dog with water-retriever ancestry'],['伴侶犬','Companion dog'],['穴に入る猟','Hunting below ground'],
 ['牛の群れを誘導','Herding cattle'],['伴侶犬','Companion dog'],['そりを引く','Pulling sleds'],
 ['獲物を拾って運ぶ','Retrieving game'],['馬車に付き添う','Accompanying carriages'],['においを追う猟','Hunting by scent']
];
window.BREEDS.forEach((breed,i)=>{
  const [height,weight,slug]=breedMetrics[i];
  breed.metrics=[height,weight,'https://www.akc.org/dog-breeds/'+slug+'/'];
  breed.work=traditionalWork[i];
});
window.BREEDS.push(
  {name:['ラブラドール・レトリーバー','Labrador Retriever'],flag:'🇬🇧',country:['英国（祖先はカナダ）','United Kingdom (ancestors from Canada)'],size:['大型','Large'],coat:['黒・黄・チョコレート','Black, yellow, chocolate'],trait:['幅広い頭とオッター・テイル','Broad head and otter tail'],history:['カナダのニューファンドランド島の作業犬を祖先とし、英国で回収犬として発展しました。','Its ancestors worked in Newfoundland, Canada. The breed developed in Britain as a retriever.'],fact:['太い付け根から先に向かって細くなる尾は、カワウソの尾にたとえられます。','The tail tapers from a thick base and is described as an otter tail.'],work:['獲物を拾って運ぶ','Retrieving game'],source:'https://www.fci.be/nomenclature/Standards/122g08-en.pdf',metrics:['55–62 cm','25–36 kg','https://www.akc.org/dog-breeds/labrador-retriever/']},
  {name:['ボーダー・コリー','Border Collie'],flag:'🇬🇧',country:['英国（英・スコットランド国境地域）','United Kingdom (English–Scottish border)'],size:['中型','Medium'],coat:['黒と白など','Black and white and other colors'],trait:['白い襟毛と先端の白い尾','White ruff and a white-tipped tail'],history:['英国の国境地帯で羊を扱う牧羊犬として発展しました。','Developed as a sheepdog in the border country of Britain.'],fact:['被毛には長めのタイプと短めのタイプがあります。','The coat may be moderately long or smooth.'],work:['羊の群れを誘導','Herding sheep'],source:'https://www.fci.be/en/nomenclature/BORDER-COLLIE-297.html',metrics:['46–56 cm','14–25 kg','https://www.akc.org/dog-breeds/border-collie/']},
  {name:['パグ','Pug'],flag:'🇨🇳',country:['中国（FCIの後援国は英国）','China (FCI patronage: Great Britain)'],size:['小型','Small'],coat:['フォーン・黒・銀・アプリコット','Fawn, black, silver, apricot'],trait:['短い鼻先、顔のしわと巻き尾','Short muzzle, facial wrinkles and curled tail'],history:['中国にルーツがあり、ヨーロッパにも渡りました。','The breed has roots in China and later reached Europe.'],fact:['耳にはローズ耳とボタン耳の形がみられます。','The ears may be rose-shaped or button-shaped.'],work:['伴侶犬','Companion dog'],source:'https://fci.be/en/nomenclature/PUG-253.html',metrics:['25–33 cm','6.3–8.2 kg','https://www.akc.org/dog-breeds/pug/']}
);
const breedGroups=[5,5,9,9,5,4,1,9,5,8,6,6,8,1,9];
window.BREEDS.push(
  {name:['サモエド','Samoyed'],flag:'🇷🇺',country:['ロシア','Russia'],size:['中型','Medium'],
   coat:['白、クリーム、または白地にビスケット色','White, cream, or white with biscuit'],
   trait:['厚い白い被毛とふさふさの尾','Thick white coat and plumed tail'],
   history:['名前はロシア北部やシベリアの人々に由来します。','It took its name from peoples of northern Russia and Siberia.'],
   fact:['口角が上がった様子は「サモエド・スマイル」と呼ばれます。','Its upturned mouth corners are often called a Samoyed smile.'],
   work:['トナカイの群れの誘導やそり引き','Herding reindeer and pulling sleds'],
   source:'https://www.fci.be/Nomenclature/Standards/212g05-en.pdf',metricSource:'FCI',metrics:['50–60 cm',null,'https://www.fci.be/Nomenclature/Standards/212g05-en.pdf'],
   countries:['RU'],checked:'2026-11-28'},
  {name:['パピヨン','Papillon'],flag:'🇫🇷🇧🇪',country:['フランスとベルギー','France and Belgium'],size:['超小型','Toy'],
   coat:['白地に色のある斑','White background with colored patches'],
   trait:['飾り毛のある大きな蝶形の耳','Large, fringed butterfly ears'],
   history:['コンチネンタル・トイ・スパニエルの立ち耳のタイプです。','It is the erect-eared variety of the Continental Toy Spaniel.'],
   fact:['パピヨンはフランス語で蝶を意味します。','Papillon means butterfly in French.'],
   work:['伴侶犬','Companion dog'],
   source:'https://www.fci.be/en/nomenclature/CONTINENTAL-TOY-SPANIEL-77.html',metricSource:'FCI',metrics:[null,null,'https://www.fci.be/en/nomenclature/CONTINENTAL-TOY-SPANIEL-77.html'],
   countries:['FR','BE'],checked:'2026-11-28'}
);
breedGroups.push(5,9);
const earTypes=[
 ['立ち耳','Upright ears'],['垂れ耳','Drop ears'],['長い垂れ耳','Long drop ears'],
 ['コウモリ耳','Bat ears'],['先端が折れる耳もある','Tip may fold'],['ボタン耳・ローズ耳','Button or rose ears'],['蝶形の立ち耳','Butterfly ears']
];
const tailTypes=[
 ['巻き尾','Curled tail'],['飾り毛のある尾','Plumed tail'],['先が細くなる尾','Tapered tail'],
 ['先が白い尾','White-tipped tail'],['短い尾','Short tail'],['カワウソのような尾','Otter tail'],['長い尾','Long tail']
];
const coatTypes=[
 ['二重の被毛','Double coat'],['短い被毛','Short coat'],['巻き毛','Curly coat'],['長く流れる被毛','Long flowing coat'],['短毛または長毛','Smooth or long coat'],['短毛・長毛・ワイヤー','Smooth, long, or wire coat'],['長めまたは短めの被毛','Rough or smooth coat']
];
const breedShapes=[
 [0,0,0],[0,0,0],[0,2,4],[1,1,2],[0,1,0],[2,6,5],[0,4,0],[3,4,1],
 [0,1,0],[1,1,0],[1,6,1],[2,3,1],[1,5,0],[4,3,6],[5,0,1],[0,1,0],[6,1,3]
];
window.BREEDS.forEach((breed,i)=>{
  const [ear,tail,hair]=breedShapes[i];
  breed.ears=earTypes[ear];breed.tail=tailTypes[tail];breed.hair=coatTypes[hair];
  breed.countries ||= Array.from(breed.flag).map(c=>String.fromCharCode(c.codePointAt(0)-127397)).join('').match(/.{2}/g);
});
window.BREEDS.push(
  {name:['マルチーズ','Maltese'],flag:'🇮🇹',country:['イタリア','Italy'],size:['超小型','Toy'],
   coat:['白','White'],trait:['まっすぐに長く流れる白い被毛','Long, straight white coat'],
   history:['地中海沿岸で古くから知られてきた小型の犬です。','A small dog long known around the Mediterranean.'],
   fact:['背中の被毛は左右に流れ、標準では縮れのない絹のような毛を求めます。','The silky hair falls straight to either side of the back.'],
   work:['伴侶犬','Companion dog'],ears:earTypes[1],tail:tailTypes[1],hair:coatTypes[3],
   source:'https://www.fci.be/Nomenclature/Standards/065g09-en.pdf',checked:'2026-11-28',countries:['IT']},
  {name:['ジャーマン・シェパード・ドッグ','German Shepherd Dog'],flag:'🇩🇪',country:['ドイツ','Germany'],size:['大型','Large'],
   coat:['黒褐色、黒、灰色など','Black and tan, black, or gray'],
   trait:['立ち耳、長い胴、ゆるくカーブする尾','Upright ears, long body, gently curved tail'],
   history:['19世紀末、ドイツの牧羊犬をもとに犬種として確立されました。','Established from German herding dogs in the late 19th century.'],
   fact:['被毛の長さで2つのタイプがあり、どちらも下毛を持ちます。','Both coat varieties have an undercoat.'],
   work:['羊の群れを誘導','Herding sheep'],ears:earTypes[0],tail:tailTypes[6],hair:coatTypes[0],
   source:'https://www.fci.be/Nomenclature/Standards/166g01-en.pdf',checked:'2026-11-28',countries:['DE']}
);
breedGroups.push(9,1);
