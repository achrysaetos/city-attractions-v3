"""Short stretches for the planner. These do not get cards in the library.

The anchors use the same OSM nodes as the walk book. A link may join two
walks, but only the individually sourced streets get any scenic credit.
"""

PASSAGES = []


def street(code, grade, scene, title, look, refs, *nodes):
    assert len(nodes) >= 2 and grade in (2, 3) and look and refs
    PASSAGES.append(dict(id=code, quality=grade, scene=scene, title=title,
                         look=look, refs=refs.split(), nodes=nodes))


def link(code, *nodes):
    assert len(nodes) >= 2
    PASSAGES.append(dict(id=code, quality=1, scene='link', title=code,
                         look='', refs=[], nodes=nodes))


street('temple', 2, 'history', 'The side of Jing’an Temple',
       'Look up at the temple roofs from Huashan Road, where Yuyuan meets the busy streets of Jing’an.',
       'C1214 G616', 313634469, 66899648)
link('huashan', 66899648, 87752335, 63338308, 640484221, 154080003)
street('wulumuqi', 2, 'shops', 'Middle Wulumuqi Road',
       'Everyday shops sit beside the newer cafés on the way to the Changle Road corner.',
       'C298 G245', 154080003, 154073129)
street('music', 3, 'arts', 'The symphony block',
       'On Middle Fuxing, look for the concert hall opposite the Blackstone Apartments. A music bookshop occupies part of the old building at No. 1331.',
       'C3156 LAS2_101 C3385', 857586380, 154073348)
link('baoqing', 154072852, 9269522770, 857586380)
street('taiyuan', 2, 'food', 'The Taiyuan fork',
       'At the fork with Fenyang, look down Taiyuan Road for the little coffee counters around Yongkang Road.',
       'G616 G607', 267671967, 601681523)
street('shops', 2, 'shops', 'The Xiangyang Park windows',
       'Look for the wide windows of the former brick building at No. 1008, overlooking Xiangyang Park.',
       'C1569 G201', 152846422, 600504932)
street('shaanxi', 2, 'shops', 'South Shaanxi Road',
       'The shops along South Shaanxi spill into the smaller streets between Julu and Xinle roads.',
       'G140 G122 G644', 131151425, 793965939, 600487399, 552679267)
street('jinxian', 2, 'food', 'Jinxian Road',
       'Look for the tiny dining rooms on Jinxian, including Chun at No. 124, and the Lyceum Theatre around the corner on South Maoming.',
       'C291 RF382 LAS2_101', 793965939, 2329789972, 483133346)
street('maoming', 2, 'architecture', 'The South Maoming apartments',
       'Look up from the shops at the curve of the Astrid Apartments where Nanchang Road meets South Maoming.',
       'C1569 G616', 483133333, 483125845, 483133323)
link('nanchang-corner', 600504932, 552679258)
link('ruijin-corner', 483133323, 109425491)
street('sinan-books', 2, 'books', 'The bookshop villa',
       'At 517 Middle Fuxing Road, Sinan Books occupies three floors of a house from the 1930s. Look for the small bar entrances around this block.',
       'G344 S_speakbranch', 109425491, 76482203, 64837059)
link('fuxing-approach', 64837059, 486179370, 479995042, 6877723754)
street('shaoxing', 2, 'arts', 'Shaoxing Road',
       'Look for the home of the Shanghai Kunqu Opera Troupe at No. 9 among the publishing houses on this small street.',
       'G520', 858404226, 109425172)
street('bourgogne', 2, 'lanes', 'The gates of Cité Bourgogne',
       'The stone gates of the lane houses are visible from South Shaanxi Road. Respect the privacy of the residents.',
       'G373 G616', 554236871, 858404226, 2151714134, 554224858)
link('jiashan', 601669709, 601675099, 601669719, 554224858)
link('jianguo', 554224858, 2974114621, 87604258)
link('yan-dang', 2412392616, 7716824722, 479305380)
street('k11', 2, 'shops', 'The art malls of Middle Huaihai',
       'Watch the scale change along the avenue between the K11 Art Mall and the green edge of Huaihai Park.',
       'G301 G644 C1566', 479305380, 7114684949, 85010431, 479298745)

link('west-nanjing', 4475361259, 132491635)
link('park-hotel', 5437083687, 5436983598)
street('club', 2, 'architecture', 'The old Shanghai Club',
       'Look for the columns of the former Shanghai Club at No. 2 near the south end of the Bund.',
       'G254 G211', 1887596136, 1887596163)
link('haiping', 5180129153, 1881511664, 475867021, 265920244, 475625948)

# Short cross streets. They allow a walk to return by a different road.
street('yongfu', 2, 'food', 'Yongfu Road',
       'Look into the small courtyards between Wuyuan and West Fuxing. Cafés and dining rooms share the old houses.',
       'C298 C291 G700', 603891525, 1168461360)
street('gaolan', 2, 'books', 'The poetry bookshop',
       'Look for the dome of the former Russian Orthodox church on Gaolan Road. The church became the poetry branch of Sinan Books.',
       'SS_GAOLAN', 601681402, 601681404)
link('south-maoming', 483133315, 483133323)
link('north-huangpi', 132491635, 476675200)
link('middle-zhejiang', 267198435, 267198558)
link('middle-fujian', 267198281, 9381975886)
link('south-shanxi', 267198280, 850261339)
link('middle-sichuan', 103781336, 654414266)
link('haimen', 78592104, 475858443)
street('croaker', 2, 'food', 'Liyuan Road near Jumen Road',
       'Look for the noodle counters near No. 501. Yu Du Lao Wei specialises in yellow croaker. Look for the fish on display before choosing a bowl.',
       'FK112_25 G346', 622622441, 601712455)
street('booksellers', 2, 'history', 'Wenmiao Road',
       'Look for the arch and the temple walls on the street once famous for its secondhand book market. Check the signs for works. Do not count on entry or on finding the stalls.',
       'G616 G140', 639305926, 1316236342)
street('small-gate', 2, 'history', 'The southwest corner of Zhonghua Road',
       'Look for the name Xiaoximen. Here the curve of the road makes the outline of the old city particularly easy to follow.',
       'G616 G205', 476556645, 476559990)
link('wall-road', 476559990, 9113968385)
street('fire-watch', 2, 'history', 'Between the south gates',
       'The names Dananmen and Xiaonanmen recall the Great and Little South Gates. Look for the old fire watchtower above the hoardings near Qiaojia Road. Stay on the main pavement.',
       'G616 G205', 9113968385, 476559359)
link('gongping', 8927288192, 475867021)
street('guangqi', 2, 'history', 'Nandan Road by Guangqi Park',
       'Look for the entrance to the garden around the tomb of Xu Guangqi. The scientist’s family gave Xujiahui its name.',
       'G297 G193', 107674056, 4881009496)
street('pudong-dining', 2, 'food', 'South Pudong Road at the Mandarin Oriental',
       'At No. 139 the hotel’s lower level is home to Yong Yi Ting, a destination for seasonal cooking from the Hangzhou region.',
       'Yong', 8927287836, 8927287894)
link('hotel-link', 8927287894, 84487132)
link('guyi-road', 7180845354, 1944332672)
street('heping', 2, 'history', 'Heping Street to the old town',
       'At the little bridge the canal and the mouth of Gonghe Street mark the change from the town roads to the old shopping lanes.',
       'G288 G800', 1944332672, 1946155957)
link('shimen', 64849276, 5312024930)
street('scale', 2, 'history', 'The city model at People’s Square',
       'At the Shanghai Urban Planning Exhibition Hall the scale model shows the sweep of the Huangpu past the old city in a single view.',
       'C1838 HO6', 5021317168, 1582517413)
street('playground', 2, 'park', 'The east side of People’s Park',
       'The path threads past the small rides at the edge of the park. Look for the glass walls of the contemporary art museum beyond the trees.',
       'C1838 G052', 1582517413, 11936982401)
link('fuzhou-crossing', 5021317168, 5436983568, 9381975894)
street('east-park', 2, 'park', 'The edge of People’s Park',
       'The line of trees marks one edge of the old racecourse, with the towers and shop signs of Middle Xizang Road just beyond.',
       'C1838 G052', 1928818273, 1582517413)
link('jiujiang-link', 1928818273, 5436983566)
link('jiujiang-east', 5436983555, 1720857537, 1728704352)
link('putuo-noodles', 8108691892, 640199276, 1545411617)
link('putuo-turn', 640199610, 156255147)
street('renhe', 2, 'food', 'Zhaojiabang Road near South Xiangyang Road',
       'Look for Ren He Guan at No. 407, known for its rich, glossy red-braised pork.',
       'RA469 G291', 1577599374, 107743908)
link('zhaojiabang', 107743908, 601675049)
street('museum-steps', 2, 'architecture', 'West Bund Museum steps',
       'Look between the pale museum volumes for glimpses of the river at the ends of the passages.',
       'WPmuseum C3745', 7424471985, 6843854861)
street('museum-front', 2, 'architecture', 'West Bund Museum gardens',
       'On the Longteng Avenue side the gardens soften the edges of the museum’s rectangular galleries.',
       'WPmuseum TANKARCH', 6843854861, 7424471996)
street('tanks', 2, 'industry', 'Longteng Avenue at TANK Shanghai',
       'Look toward the river for the white cylinders. The five former aviation fuel tanks now form part of a gallery complex.',
       'TANKARCH TANKDB', 7424471996, 2413787616)
link('west-bank', 6843854859, 5330450392)
street('yan-green', 2, 'park', 'The little bridge in Yanzhong Park',
       'Look down from the little bridge at the narrow strip of water framed by planting below the elevated roads.',
       'C1566 G301', 1469016764, 1572286538)
link('huangpi', 1572286538, 479305781)
street('k11-turn', 2, 'shops', 'South Huangpi Road by K11',
       'Look for the art installations at the edge of K11, on the approach to the broad shopping street.',
       'C1569', 87752549, 85010431)
street('weihai', 2, 'shops', 'The Weihai Road side of HKRI Taikoo Hui',
       'Look up at the towers of Taikoo Hui. On this side of the complex the hotels face the narrower Weihai Road.',
       'LAS2_108 G039', 1490095298, 64846820)
street('jiaxiu', 2, 'history', 'Maoming Road by Lane 120',
       'At Lane 120, look for the signs for the former home of Mao Zedong. The house gives a sense of how a family lived behind a stone gate in the 1920s.',
       'G640 VG710_33', 477582652, 477584345)
link('weihai-west', 477582652, 1490095298)
link('maoming-cross', 477584345, 479307282)
link('da-gu', 1572281623, 477576916)
link('qinghai', 4475361259, 64846820)
