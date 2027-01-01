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
