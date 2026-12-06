const materials={"rubber":"#292d2b","silver":"#c1c4b8","steel":"#53605c","green":"#206052","chain":"#463e31","leather":"#613c2b","wood":"#aa713e","amber":"#986338","honey":"#bd8650"};
const parts=[["Bánh trước","ring","Lốp","rubber",[[-1.02,0.325,0],0.301,0.024]],["Bánh trước","ring","Vành","silver",[[-1.02,0.325,0],0.275,0.011]],["Bánh trước","rod","Đùm","steel",[[-1.02,0.325,-0.045],[-1.02,0.325,0.045],0.027]],["Bánh trước","rod","Nan hoa","silver",[[-0.9991723396877364,0.3130748766917503,-0.034],[-0.745,0.325,0],0.0032]],["Bánh trước","rod","Nan hoa","silver",[[-1.0023481221922286,0.3412607259942324,0.034],[-0.7518948241499985,0.3861932568379865,0],0.0032]],["Bánh trước","rod","Nan hoa","silver",[[-0.9960608093769824,0.32329261828672484,-0.034],[-0.7722335613268347,0.4443180282573285,0],0.0032]],["Bánh trước","rod","Nan hoa","silver",[[-1.011151472230324,0.34730927063597716,0.034],[-0.8049963423212918,0.49645969551115177,0],0.0032]],["Bánh trước","rod","Nan hoa","silver",[[-0.9976907293640229,0.33384852776967605,-0.034],[-0.8485403044888482,0.5400036576787082,0],0.0032]],["Bánh trước","rod","Nan hoa","silver",[[-1.0217073817132751,0.3489391906230176,0.034],[-0.9006819717426715,0.5727664386731652,0],0.0032]],["Bánh trước","rod","Nan hoa","silver",[[-1.0037392740057676,0.34265187780777145,-0.034],[-0.9588067431620135,0.5931051758500016,0],0.0032]],["Bánh trước","rod","Nan hoa","silver",[[-1.0319251233082496,0.3458276603122636,0.034],[-1.02,0.6000000000000001,0],0.0032]],["Bánh trước","rod","Nan hoa","silver",[[-1.013008454855387,0.3479590569599633,-0.034],[-1.0811932568379865,0.5931051758500016,0],0.0032]],["Bánh trước","rod","Nan hoa","silver",[[-1.0397809479799858,0.33859095644217496,0.034],[-1.1393180282573285,0.5727664386731652,0],0.0032]],["Bánh trước","rod","Nan hoa","silver",[[-1.0236623969665712,0.34871891330687915,-0.034],[-1.1914596955111518,0.5400036576787083,0],0.0032]],["Bánh trước","rod","Nan hoa","silver",[[-1.0437189133068792,0.32866239696657135,0.034],[-1.2350036576787082,0.4964596955111519,0],0.0032]],["Bánh trước","rod","Nan hoa","silver",[[-1.033590956442175,0.34478094797998576,-0.034],[-1.2677664386731653,0.4443180282573285,0],0.0032]],["Bánh trước","rod","Nan hoa","silver",[[-1.0429590569599634,0.3180084548553871,0.034],[-1.2881051758500015,0.3861932568379864,0],0.0032]],["Bánh trước","rod","Nan hoa","silver",[[-1.0408276603122637,0.3369251233082497,-0.034],[-1.295,0.32500000000000007,0],0.0032]],["Bánh trước","rod","Nan hoa","silver",[[-1.0376518778077715,0.3087392740057676,0.034],[-1.2881051758500015,0.2638067431620137,0],0.0032]],["Bánh trước","rod","Nan hoa","silver",[[-1.0439391906230175,0.3267073817132752,-0.034],[-1.2677664386731653,0.20568197174267155,0],0.0032]],["Bánh trước","rod","Nan hoa","silver",[[-1.028848527769676,0.30269072936402286,0.034],[-1.2350036576787082,0.1535403044888482,0],0.0032]],["Bánh trước","rod","Nan hoa","silver",[[-1.0423092706359771,0.31615147223032397,-0.034],[-1.1914596955111518,0.10999634232129182,0],0.0032]],["Bánh trước","rod","Nan hoa","silver",[[-1.018292618286725,0.30106080937698243,0.034],[-1.1393180282573285,0.07723356132683476,0],0.0032]],["Bánh trước","rod","Nan hoa","silver",[[-1.0362607259942325,0.30734812219222857,-0.034],[-1.0811932568379865,0.05689482414999847,0],0.0032]],["Bánh trước","rod","Nan hoa","silver",[[-1.0080748766917504,0.3041723396877364,0.034],[-1.02,0.04999999999999999,0],0.0032]],["Bánh trước","rod","Nan hoa","silver",[[-1.026991545144613,0.3020409430400367,-0.034],[-0.9588067431620139,0.05689482414999841,0],0.0032]],["Bánh trước","rod","Nan hoa","silver",[[-1.0002190520200143,0.31140904355782506,0.034],[-0.9006819717426716,0.0772335613268347,0],0.0032]],["Bánh trước","rod","Nan hoa","silver",[[-1.0163376030334286,0.30128108669312087,-0.034],[-0.8485403044888483,0.10999634232129177,0],0.0032]],["Bánh trước","rod","Nan hoa","silver",[[-0.9962810866931209,0.3213376030334287,0.034],[-0.8049963423212918,0.15354030448884823,0],0.0032]],["Bánh trước","rod","Nan hoa","silver",[[-1.006409043557825,0.30521905202001426,-0.034],[-0.7722335613268347,0.2056819717426717,0],0.0032]],["Bánh trước","rod","Nan hoa","silver",[[-0.9970409430400367,0.3319915451446129,0.034],[-0.7518948241499985,0.26380674316201347,0],0.0032]],["Bánh sau phải","ring","Lốp","rubber",[[0.76,0.325,0.55],0.301,0.024]],["Bánh sau phải","ring","Vành","silver",[[0.76,0.325,0.55],0.275,0.011]],["Bánh sau phải","rod","Đùm","steel",[[0.76,0.325,0.505],[0.76,0.325,0.5950000000000001],0.027]],["Bánh sau phải","rod","Nan hoa","silver",[[0.7808276603122636,0.3130748766917503,0.516],[1.0350000000000001,0.325,0.55],0.0032]],["Bánh sau phải","rod","Nan hoa","silver",[[0.7776518778077715,0.3412607259942324,0.5840000000000001],[1.0281051758500015,0.3861932568379865,0.55],0.0032]],["Bánh sau phải","rod","Nan hoa","silver",[[0.7839391906230176,0.32329261828672484,0.516],[1.0077664386731653,0.4443180282573285,0.55],0.0032]],["Bánh sau phải","rod","Nan hoa","silver",[[0.768848527769676,0.34730927063597716,0.5840000000000001],[0.9750036576787082,0.49645969551115177,0.55],0.0032]],["Bánh sau phải","rod","Nan hoa","silver",[[0.7823092706359771,0.33384852776967605,0.516],[0.9314596955111518,0.5400036576787082,0.55],0.0032]],["Bánh sau phải","rod","Nan hoa","silver",[[0.7582926182867249,0.3489391906230176,0.5840000000000001],[0.8793180282573285,0.5727664386731652,0.55],0.0032]],["Bánh sau phải","rod","Nan hoa","silver",[[0.7762607259942325,0.34265187780777145,0.516],[0.8211932568379865,0.5931051758500016,0.55],0.0032]],["Bánh sau phải","rod","Nan hoa","silver",[[0.7480748766917503,0.3458276603122636,0.5840000000000001],[0.76,0.6000000000000001,0.55],0.0032]],["Bánh sau phải","rod","Nan hoa","silver",[[0.7669915451446129,0.3479590569599633,0.516],[0.6988067431620135,0.5931051758500016,0.55],0.0032]],["Bánh sau phải","rod","Nan hoa","silver",[[0.7402190520200143,0.33859095644217496,0.5840000000000001],[0.6406819717426715,0.5727664386731652,0.55],0.0032]],["Bánh sau phải","rod","Nan hoa","silver",[[0.7563376030334287,0.34871891330687915,0.516],[0.5885403044888483,0.5400036576787083,0.55],0.0032]],["Bánh sau phải","rod","Nan hoa","silver",[[0.7362810866931209,0.32866239696657135,0.5840000000000001],[0.5449963423212919,0.4964596955111519,0.55],0.0032]],["Bánh sau phải","rod","Nan hoa","silver",[[0.746409043557825,0.34478094797998576,0.516],[0.5122335613268347,0.4443180282573285,0.55],0.0032]],["Bánh sau phải","rod","Nan hoa","silver",[[0.7370409430400366,0.3180084548553871,0.5840000000000001],[0.49189482414999847,0.3861932568379864,0.55],0.0032]],["Bánh sau phải","rod","Nan hoa","silver",[[0.7391723396877364,0.3369251233082497,0.516],[0.485,0.32500000000000007,0.55],0.0032]],["Bánh sau phải","rod","Nan hoa","silver",[[0.7423481221922286,0.3087392740057676,0.5840000000000001],[0.49189482414999847,0.2638067431620137,0.55],0.0032]],["Bánh sau phải","rod","Nan hoa","silver",[[0.7360608093769824,0.3267073817132752,0.516],[0.5122335613268347,0.20568197174267155,0.55],0.0032]],["Bánh sau phải","rod","Nan hoa","silver",[[0.751151472230324,0.30269072936402286,0.5840000000000001],[0.5449963423212918,0.1535403044888482,0.55],0.0032]],["Bánh sau phải","rod","Nan hoa","silver",[[0.7376907293640229,0.31615147223032397,0.516],[0.5885403044888482,0.10999634232129182,0.55],0.0032]],["Bánh sau phải","rod","Nan hoa","silver",[[0.7617073817132751,0.30106080937698243,0.5840000000000001],[0.6406819717426715,0.07723356132683476,0.55],0.0032]],["Bánh sau phải","rod","Nan hoa","silver",[[0.7437392740057676,0.30734812219222857,0.516],[0.6988067431620135,0.05689482414999847,0.55],0.0032]],["Bánh sau phải","rod","Nan hoa","silver",[[0.7719251233082497,0.3041723396877364,0.5840000000000001],[0.76,0.04999999999999999,0.55],0.0032]],["Bánh sau phải","rod","Nan hoa","silver",[[0.753008454855387,0.3020409430400367,0.516],[0.8211932568379862,0.05689482414999841,0.55],0.0032]],["Bánh sau phải","rod","Nan hoa","silver",[[0.7797809479799858,0.31140904355782506,0.5840000000000001],[0.8793180282573284,0.0772335613268347,0.55],0.0032]],["Bánh sau phải","rod","Nan hoa","silver",[[0.7636623969665713,0.30128108669312087,0.516],[0.9314596955111517,0.10999634232129177,0.55],0.0032]],["Bánh sau phải","rod","Nan hoa","silver",[[0.7837189133068792,0.3213376030334287,0.5840000000000001],[0.9750036576787082,0.15354030448884823,0.55],0.0032]],["Bánh sau phải","rod","Nan hoa","silver",[[0.773590956442175,0.30521905202001426,0.516],[1.0077664386731653,0.2056819717426717,0.55],0.0032]],["Bánh sau phải","rod","Nan hoa","silver",[[0.7829590569599634,0.3319915451446129,0.5840000000000001],[1.0281051758500015,0.26380674316201347,0.55],0.0032]],["Bánh sau trái","ring","Lốp","rubber",[[0.76,0.325,-0.55],0.301,0.024]],["Bánh sau trái","ring","Vành","silver",[[0.76,0.325,-0.55],0.275,0.011]],["Bánh sau trái","rod","Đùm","steel",[[0.76,0.325,-0.5950000000000001],[0.76,0.325,-0.505],0.027]],["Bánh sau trái","rod","Nan hoa","silver",[[0.7808276603122636,0.3130748766917503,-0.5840000000000001],[1.0350000000000001,0.325,-0.55],0.0032]],["Bánh sau trái","rod","Nan hoa","silver",[[0.7776518778077715,0.3412607259942324,-0.516],[1.0281051758500015,0.3861932568379865,-0.55],0.0032]],["Bánh sau trái","rod","Nan hoa","silver",[[0.7839391906230176,0.32329261828672484,-0.5840000000000001],[1.0077664386731653,0.4443180282573285,-0.55],0.0032]],["Bánh sau trái","rod","Nan hoa","silver",[[0.768848527769676,0.34730927063597716,-0.516],[0.9750036576787082,0.49645969551115177,-0.55],0.0032]],["Bánh sau trái","rod","Nan hoa","silver",[[0.7823092706359771,0.33384852776967605,-0.5840000000000001],[0.9314596955111518,0.5400036576787082,-0.55],0.0032]],["Bánh sau trái","rod","Nan hoa","silver",[[0.7582926182867249,0.3489391906230176,-0.516],[0.8793180282573285,0.5727664386731652,-0.55],0.0032]],["Bánh sau trái","rod","Nan hoa","silver",[[0.7762607259942325,0.34265187780777145,-0.5840000000000001],[0.8211932568379865,0.5931051758500016,-0.55],0.0032]],["Bánh sau trái","rod","Nan hoa","silver",[[0.7480748766917503,0.3458276603122636,-0.516],[0.76,0.6000000000000001,-0.55],0.0032]],["Bánh sau trái","rod","Nan hoa","silver",[[0.7669915451446129,0.3479590569599633,-0.5840000000000001],[0.6988067431620135,0.5931051758500016,-0.55],0.0032]],["Bánh sau trái","rod","Nan hoa","silver",[[0.7402190520200143,0.33859095644217496,-0.516],[0.6406819717426715,0.5727664386731652,-0.55],0.0032]],["Bánh sau trái","rod","Nan hoa","silver",[[0.7563376030334287,0.34871891330687915,-0.5840000000000001],[0.5885403044888483,0.5400036576787083,-0.55],0.0032]],["Bánh sau trái","rod","Nan hoa","silver",[[0.7362810866931209,0.32866239696657135,-0.516],[0.5449963423212919,0.4964596955111519,-0.55],0.0032]],["Bánh sau trái","rod","Nan hoa","silver",[[0.746409043557825,0.34478094797998576,-0.5840000000000001],[0.5122335613268347,0.4443180282573285,-0.55],0.0032]],["Bánh sau trái","rod","Nan hoa","silver",[[0.7370409430400366,0.3180084548553871,-0.516],[0.49189482414999847,0.3861932568379864,-0.55],0.0032]],["Bánh sau trái","rod","Nan hoa","silver",[[0.7391723396877364,0.3369251233082497,-0.5840000000000001],[0.485,0.32500000000000007,-0.55],0.0032]],["Bánh sau trái","rod","Nan hoa","silver",[[0.7423481221922286,0.3087392740057676,-0.516],[0.49189482414999847,0.2638067431620137,-0.55],0.0032]],["Bánh sau trái","rod","Nan hoa","silver",[[0.7360608093769824,0.3267073817132752,-0.5840000000000001],[0.5122335613268347,0.20568197174267155,-0.55],0.0032]],["Bánh sau trái","rod","Nan hoa","silver",[[0.751151472230324,0.30269072936402286,-0.516],[0.5449963423212918,0.1535403044888482,-0.55],0.0032]],["Bánh sau trái","rod","Nan hoa","silver",[[0.7376907293640229,0.31615147223032397,-0.5840000000000001],[0.5885403044888482,0.10999634232129182,-0.55],0.0032]],["Bánh sau trái","rod","Nan hoa","silver",[[0.7617073817132751,0.30106080937698243,-0.516],[0.6406819717426715,0.07723356132683476,-0.55],0.0032]],["Bánh sau trái","rod","Nan hoa","silver",[[0.7437392740057676,0.30734812219222857,-0.5840000000000001],[0.6988067431620135,0.05689482414999847,-0.55],0.0032]],["Bánh sau trái","rod","Nan hoa","silver",[[0.7719251233082497,0.3041723396877364,-0.516],[0.76,0.04999999999999999,-0.55],0.0032]],["Bánh sau trái","rod","Nan hoa","silver",[[0.753008454855387,0.3020409430400367,-0.5840000000000001],[0.8211932568379862,0.05689482414999841,-0.55],0.0032]],["Bánh sau trái","rod","Nan hoa","silver",[[0.7797809479799858,0.31140904355782506,-0.516],[0.8793180282573284,0.0772335613268347,-0.55],0.0032]],["Bánh sau trái","rod","Nan hoa","silver",[[0.7636623969665713,0.30128108669312087,-0.5840000000000001],[0.9314596955111517,0.10999634232129177,-0.55],0.0032]],["Bánh sau trái","rod","Nan hoa","silver",[[0.7837189133068792,0.3213376030334287,-0.516],[0.9750036576787082,0.15354030448884823,-0.55],0.0032]],["Bánh sau trái","rod","Nan hoa","silver",[[0.773590956442175,0.30521905202001426,-0.5840000000000001],[1.0077664386731653,0.2056819717426717,-0.55],0.0032]],["Bánh sau trái","rod","Nan hoa","silver",[[0.7829590569599634,0.3319915451446129,-0.516],[1.0281051758500015,0.26380674316201347,-0.55],0.0032]],["Khung sườn","rod","Ống khung","green",[[-0.31,0.31,0],[-0.13,0.81,0],0.024]],["Khung sườn","rod","Ống khung","green",[[-0.13,0.81,0],[-0.83,0.86,0],0.024]],["Khung sườn","rod","Ống khung","green",[[-0.88,0.71,0],[-0.31,0.31,0],0.024]],["Khung sườn","rod","Ống khung","green",[[-0.88,0.71,0],[-0.83,0.86,0],0.024]],["Khung sườn","rod","Thanh dọc","green",[[-0.31,0.31,0],[0.76,0.33,-0.32],0.023]],["Khung sườn","rod","Giằng chéo","green",[[-0.13,0.81,0],[0.175,0.515,-0.32],0.021]],["Khung sườn","rod","Gối đỡ sàn","green",[[0.76,0.325,-0.32],[0.76,0.52,-0.32],0.03]],["Khung sườn","rod","Giằng trước sàn","green",[[0.1,0.39,-0.14400000000000002],[0.25,0.52,-0.32],0.021]],["Khung sườn","rod","Đà dọc","green",[[0.18,0.515,-0.32],[1.35,0.515,-0.32],0.025]],["Khung sườn","rod","Thanh dọc","green",[[-0.31,0.31,0],[0.76,0.33,0.32],0.023]],["Khung sườn","rod","Giằng chéo","green",[[-0.13,0.81,0],[0.175,0.515,0.32],0.021]],["Khung sườn","rod","Gối đỡ sàn","green",[[0.76,0.325,0.32],[0.76,0.52,0.32],0.03]],["Khung sườn","rod","Giằng trước sàn","green",[[0.1,0.39,0.14400000000000002],[0.25,0.52,0.32],0.021]],["Khung sườn","rod","Đà dọc","green",[[0.18,0.515,0.32],[1.35,0.515,0.32],0.025]],["Khung sườn","rod","Trục sau","steel",[[0.76,0.325,-0.55],[0.76,0.325,0.55],0.018]],["Càng và tay lái","rod","Càng","green",[[-1.02,0.325,-0.047],[-0.92,0.65,-0.052],0.016]],["Càng và tay lái","rod","Vai càng","green",[[-0.92,0.65,-0.052],[-0.88,0.71,0],0.021]],["Càng và tay lái","rod","Càng","green",[[-1.02,0.325,0.047],[-0.92,0.65,0.052],0.016]],["Càng và tay lái","rod","Vai càng","green",[[-0.92,0.65,0.052],[-0.88,0.71,0],0.021]],["Càng và tay lái","rod","Cổ lái","silver",[[-0.83,0.86,0],[-0.8,0.98,0],0.018]],["Càng và tay lái","rod","Pô tăng","silver",[[-0.8,0.98,0],[-0.89,1.01,0],0.015]],["Càng và tay lái","rod","Ghi đông","silver",[[-0.89,1.01,0],[-0.88,1.01,-0.15],0.012]],["Càng và tay lái","rod","Cánh ghi đông","silver",[[-0.88,1.01,-0.15],[-0.79,1.035,-0.21],0.012]],["Càng và tay lái","rod","Tay nắm","rubber",[[-0.79,1.035,-0.21],[-0.7,1.035,-0.23],0.018]],["Càng và tay lái","rod","Ghi đông","silver",[[-0.89,1.01,0],[-0.88,1.01,0.15],0.012]],["Càng và tay lái","rod","Cánh ghi đông","silver",[[-0.88,1.01,0.15],[-0.79,1.035,0.21],0.012]],["Càng và tay lái","rod","Tay nắm","rubber",[[-0.79,1.035,0.21],[-0.7,1.035,0.23],0.018]],["Yên","rod","Cọc yên","silver",[[-0.13,0.81,0],[-0.093,0.91,0],0.016]],["Yên","ball","Yên da","leather",[[-0.105,0.92,0],[0.13,0.036,0.083]]],["Yên","ball","Mũi yên","leather",[[-0.19,0.917,0],[0.085,0.025,0.041]]],["Truyền động","ring","Đĩa xích","steel",[[-0.31,0.31,0.092],0.091,0.009]],["Truyền động","rod","Chấu đĩa","steel",[[-0.31,0.31,0.092],[-0.219,0.31,0.092],0.008]],["Truyền động","rod","Chấu đĩa","steel",[[-0.31,0.31,0.092],[-0.28187945351187976,0.39654614298285895,0.092],0.008]],["Truyền động","rod","Chấu đĩa","steel",[[-0.31,0.31,0.092],[-0.3836205464881202,0.36348845795861506,0.092],0.008]],["Truyền động","rod","Chấu đĩa","steel",[[-0.31,0.31,0.092],[-0.3836205464881202,0.25651154204138493,0.092],0.008]],["Truyền động","rod","Chấu đĩa","steel",[[-0.31,0.31,0.092],[-0.2818794535118798,0.22345385701714102,0.092],0.008]],["Truyền động","ring","Đĩa xích","steel",[[0.76,0.325,0.092],0.047,0.009]],["Truyền động","rod","Chấu đĩa","steel",[[0.76,0.325,0.092],[0.807,0.325,0.092],0.008]],["Truyền động","rod","Chấu đĩa","steel",[[0.76,0.325,0.092],[0.7745237987356225,0.3696996562658722,0.092],0.008]],["Truyền động","rod","Chấu đĩa","steel",[[0.76,0.325,0.092],[0.7219762012643774,0.35262590685774625,0.092],0.008]],["Truyền động","rod","Chấu đĩa","steel",[[0.76,0.325,0.092],[0.7219762012643774,0.29737409314225377,0.092],0.008]],["Truyền động","rod","Chấu đĩa","steel",[[0.76,0.325,0.092],[0.7745237987356225,0.28030034373412777,0.092],0.008]],["Truyền động","rod","Nhánh xích","chain",[[-0.31,0.213,0.092],[0.76,0.272,0.092],0.007]],["Truyền động","rod","Trục giữa","steel",[[-0.31,0.31,0],[-0.31,0.31,-0.115],0.018]],["Truyền động","rod","Đùi đĩa","silver",[[-0.31,0.31,-0.115],[-0.43,0.22,-0.115],0.013]],["Truyền động","box","Bàn đạp","rubber",[[-0.43,0.22,-0.161],[0.084,0.024,0.096]]],["Truyền động","rod","Nhánh xích","chain",[[-0.31,0.40700000000000003,0.092],[0.76,0.378,0.092],0.007]],["Truyền động","rod","Trục giữa","steel",[[-0.31,0.31,0],[-0.31,0.31,0.115],0.018]],["Truyền động","rod","Đùi đĩa","silver",[[-0.31,0.31,0.115],[-0.19,0.4,0.115],0.013]],["Truyền động","box","Bàn đạp","rubber",[[-0.19,0.4,0.161],[0.084,0.024,0.096]]],["Thùng gỗ","box","Ván sàn 1","honey",[[0.765,0.556,-0.3745],[1.18,0.032,0.103]]],["Thùng gỗ","box","Ván sàn 2","wood",[[0.765,0.556,-0.2675],[1.18,0.032,0.103]]],["Thùng gỗ","box","Ván sàn 3","amber",[[0.765,0.556,-0.1605],[1.18,0.032,0.103]]],["Thùng gỗ","box","Ván sàn 4","honey",[[0.765,0.556,-0.0535],[1.18,0.032,0.103]]],["Thùng gỗ","box","Ván sàn 5","wood",[[0.765,0.556,0.0535],[1.18,0.032,0.103]]],["Thùng gỗ","box","Ván sàn 6","amber",[[0.765,0.556,0.1605],[1.18,0.032,0.103]]],["Thùng gỗ","box","Ván sàn 7","honey",[[0.765,0.556,0.2675],[1.18,0.032,0.103]]],["Thùng gỗ","box","Ván sàn 8","wood",[[0.765,0.556,0.3745],[1.18,0.032,0.103]]],["Thùng gỗ","box","Ván mạn","wood",[[0.765,0.616,-0.441],[1.21,0.084,0.025]]],["Thùng gỗ","box","Ván đầu","honey",[[0.17,0.616,0],[0.024,0.084,0.856]]],["Thùng gỗ","box","Ván mạn","amber",[[0.765,0.707,-0.441],[1.21,0.084,0.025]]],["Thùng gỗ","box","Ván đầu","wood",[[0.17,0.707,0],[0.024,0.084,0.856]]],["Thùng gỗ","box","Nẹp thép","green",[[0.195,0.65,-0.46],[0.034,0.207,0.012]]],["Thùng gỗ","ball","Đinh tán","silver",[[0.195,0.603,-0.469],[0.007,0.007,0.004]]],["Thùng gỗ","ball","Đinh tán","silver",[[0.195,0.71,-0.469],[0.007,0.007,0.004]]],["Thùng gỗ","box","Nẹp thép","green",[[0.765,0.65,-0.46],[0.034,0.207,0.012]]],["Thùng gỗ","ball","Đinh tán","silver",[[0.765,0.603,-0.469],[0.007,0.007,0.004]]],["Thùng gỗ","ball","Đinh tán","silver",[[0.765,0.71,-0.469],[0.007,0.007,0.004]]],["Thùng gỗ","box","Nẹp thép","green",[[1.335,0.65,-0.46],[0.034,0.207,0.012]]],["Thùng gỗ","ball","Đinh tán","silver",[[1.335,0.603,-0.469],[0.007,0.007,0.004]]],["Thùng gỗ","ball","Đinh tán","silver",[[1.335,0.71,-0.469],[0.007,0.007,0.004]]],["Thùng gỗ","rod","Xà ngang","green",[[0.265,0.522,-0.444],[0.265,0.522,0.444],0.022]],["Thùng gỗ","box","Ván mạn","wood",[[0.765,0.616,0.441],[1.21,0.084,0.025]]],["Thùng gỗ","box","Ván đầu","honey",[[1.3599999999999999,0.616,0],[0.024,0.084,0.856]]],["Thùng gỗ","box","Ván mạn","amber",[[0.765,0.707,0.441],[1.21,0.084,0.025]]],["Thùng gỗ","box","Ván đầu","wood",[[1.3599999999999999,0.707,0],[0.024,0.084,0.856]]],["Thùng gỗ","box","Nẹp thép","green",[[0.195,0.65,0.46],[0.034,0.207,0.012]]],["Thùng gỗ","ball","Đinh tán","silver",[[0.195,0.603,0.469],[0.007,0.007,0.004]]],["Thùng gỗ","ball","Đinh tán","silver",[[0.195,0.71,0.469],[0.007,0.007,0.004]]],["Thùng gỗ","box","Nẹp thép","green",[[0.765,0.65,0.46],[0.034,0.207,0.012]]],["Thùng gỗ","ball","Đinh tán","silver",[[0.765,0.603,0.469],[0.007,0.007,0.004]]],["Thùng gỗ","ball","Đinh tán","silver",[[0.765,0.71,0.469],[0.007,0.007,0.004]]],["Thùng gỗ","box","Nẹp thép","green",[[1.335,0.65,0.46],[0.034,0.207,0.012]]],["Thùng gỗ","ball","Đinh tán","silver",[[1.335,0.603,0.469],[0.007,0.007,0.004]]],["Thùng gỗ","ball","Đinh tán","silver",[[1.335,0.71,0.469],[0.007,0.007,0.004]]],["Thùng gỗ","rod","Xà ngang","green",[[1.2650000000000001,0.522,-0.444],[1.2650000000000001,0.522,0.444],0.022]]];
function originalBuild(T,id,{basic=false}={}) {
 const root=new T.Group(); root.name=id||"xe-ba-gac";
 const groups=new Map(), palette={};
 for(const [key,color] of Object.entries(materials)) palette[key]=basic?new T.MeshBasicMaterial({color}):new T.MeshStandardMaterial({color,roughness:.77,metalness:["silver","steel"].includes(key)?.40:0});
 const v=a=>new T.Vector3(...a);
 for(const [group,type,name,mat,args] of parts){
 if(!groups.has(group)){const g=new T.Group();g.name=group;root.add(g);groups.set(group,g)}
 const [a,b,c]=args;let geo;
 if(type==="rod")geo=new T.CylinderGeometry(c,c,v(a).distanceTo(v(b)),basic?8:12);
 if(type==="ring")geo=new T.TorusGeometry(b,c,basic?6:10,basic?40:64);
 if(type==="box")geo=new T.BoxGeometry(...b);
 if(type==="ball")geo=new T.SphereGeometry(1,16,10);
 const mesh=new T.Mesh(geo,palette[mat]);mesh.name=name;mesh.position.copy(v(a));
 if(type==="rod"){mesh.position.lerp(v(b),.5);mesh.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),v(b).sub(v(a)).normalize())}
 if(type==="ball")mesh.scale.copy(v(b));groups.get(group).add(mesh);
 }return root;
}

function repairKit(T, root, basic){
 const v=a=>Array.isArray(a)?new T.Vector3(...a):a.clone(), y=new T.Vector3(0,1,0), z=new T.Vector3(0,0,1), x=new T.Vector3(1,0,0);
 const group=n=>{const g=new T.Group();g.name=n;root.add(g);return g};
 const mat=(name,color,roughness=.67,metalness=0)=>{const m=basic?new T.MeshBasicMaterial({color}):new T.MeshStandardMaterial({color,roughness,metalness});m.name=name;return m};
 const mesh=(g,n,geo,m,at)=>{const o=new T.Mesh(geo,m);o.name=n;if(at)o.position.copy(v(at));g.add(o);return o};
 const box=(g,n,p,size,m,rot)=>{const o=mesh(g,n,new T.BoxGeometry(...size),m,p);if(rot)o.rotation.set(...rot);return o};
 const rod=(g,n,a,b,r,m,faces=10,r2=r)=>{a=v(a);b=v(b);const dir=b.clone().sub(a);const o=mesh(g,n,new T.CylinderGeometry(r2,r,dir.length(),faces),m,a.clone().lerp(b,.5));o.quaternion.setFromUnitVectors(y,dir.normalize());return o};
 const tube=(g,n,pp,r,m,segments=24,faces=7)=>mesh(g,n,new T.TubeGeometry(new T.CatmullRomCurve3(pp.map(v),false,'centripetal'),segments,r,faces,false),m);
 const tor=(g,n,p,r,w,m,axis=z,segments=44)=>{const o=mesh(g,n,new T.TorusGeometry(r,w,8,segments),m,p);o.quaternion.setFromUnitVectors(z,v(axis).normalize());return o};
 const sph=(g,n,p,sc,m)=>{const o=mesh(g,n,new T.SphereGeometry(1,16,12),m,p);o.scale.set(...sc);return o};
 const batch=(g,n,parts)=>{const pools=new Map();for(const o of parts){o.updateMatrix();const geo=o.geometry.index?o.geometry.toNonIndexed():o.geometry.clone();geo.applyMatrix4(o.matrix);let pool=pools.get(o.material);if(!pool){pool=[[],[],[]];pools.set(o.material,pool)};for(const [i,name] of ['position','normal','uv'].entries()){const a=geo.getAttribute(name)?.array; if(a)for(const e of a)pool[i].push(e)};o.removeFromParent();geo.dispose();o.geometry.dispose();}
 for(const [material,[p,no,uv]] of pools){const geo=new T.BufferGeometry();geo.setAttribute('position',new T.Float32BufferAttribute(p,3));geo.setAttribute('normal',new T.Float32BufferAttribute(no,3));if(uv.length)geo.setAttribute('uv',new T.Float32BufferAttribute(uv,2));mesh(g,n,geo,material);}
 };
 const cut=(re)=>{const remove=[];root.traverse(o=>{if(o!==root&&re.test(o.name))remove.push(o)});for(const o of remove)o.removeFromParent()};
 const rgb=(materials)=>{root.traverse(o=>{if(o.isMesh){const m=materials(o);if(m)o.material=m}})};
 const clamp=(a,l,h)=>Math.min(h,Math.max(l,a));
 const P=Math.PI;
 return {v,x,y,z,group,mat,mesh,box,rod,tube,tor,sph,batch,cut,rgb,clamp,P};
}

function previousBuild(T,id,{basic=false}={}){
 const root=originalBuild(T,id,{basic});const {x,y,z,group,mat,box,rod,tube,tor,sph,batch,cut,rgb,P}=repairKit(T,root,basic);
 cut(/^(Nhánh xích|Chấu đĩa|Đĩa xích|Gối đỡ sàn|Đinh tán)$/);
 const teal=mat('Thép sơn xanh cũ','#245747',.63,.10), iron=mat('Thép đúc xám','#4b5552',.64,.34), silver=mat('Thép mạ ốc','#adb3ab',.39,.60), chain=mat('Thép xích ám dầu','#5b5446',.60,.42), pin=mat('Đinh xích thép','#8c8575',.50,.64), wire=mat('Cao su bọc dây','#303332',.85), red=mat('Nhựa phản quang đỏ','#9e3d2d',.37), yellow=mat('Đèn phản quang hổ phách','#ca7b36',.45);
 const ch=group('Truyền lực: đĩa trước, xích liền và trục sau');
 const a=[-.31,.31], b=[.76,.325], rr=[.093,.048], cp=.103;
 const disc=(c,r)=>{const q=[];const [X,Y]=c;
  q.push(rod(ch,'Moay-ơ đĩa',[X,Y,cp-.011],[X,Y,cp+.011],r*.235,iron,24));
  for(let i=0;i<5;i++){const t=2*P*i/5+.16,t2=t+.22;q.push(rod(ch,'Chấu cong',[X+Math.cos(t)*r*.17,Y+Math.sin(t)*r*.17,cp],[X+Math.cos(t2)*r*.84,Y+Math.sin(t2)*r*.84,cp],r*.08,iron,6));}
  q.push(tor(ch,'Vành đĩa đặc',[X,Y,cp],r*.85,r*.084,iron,z,48));
  const num=Math.round(2*P*r/.0127);
  for(let i=0;i<num;i++){const t=2*P*i/num; q.push(box(ch,'Răng đĩa',[X+Math.cos(t)*r*.929,Y+Math.sin(t)*r*.929,cp],[.0115,.006,.0065],silver,[0,0,t]));}
  batch(ch,'Đĩa răng thép',q);
 };
 disc(a,rr[0]);disc(b,rr[1]);
 const phi=Math.atan2(b[1]-a[1],b[0]-a[0]), len=Math.hypot(b[1]-a[1],b[0]-a[0]), d=Math.asin((rr[0]-rr[1])/len), t=phi+P/2-d, u=phi-P/2+d;
 const p=(c,r,h)=>[c[0]+r*Math.cos(h),c[1]+r*Math.sin(h),cp];
 const pond=[];
 function line(q1,q2,n){for(let i=0;i<n;i++)pond.push(q1.map((v,j)=>v+(q2[j]-v)*i/n));}
 function arc(c,r,s,e,n){for(let i=0;i<n;i++)pond.push(p(c,r,s+(e-s)*i/n));}
 line(p(a,rr[0],t),p(b,rr[1],t),84);
 arc(b,rr[1],t,u,12);
 line(p(b,rr[1],u),p(a,rr[0],u),84);
 arc(a,rr[0],u,t-2*P,24);
 const links=[];
 for(let i=0;i<pond.length;i++){const q=pond[i],r=pond[(i+1)%pond.length], mx=(q[0]+r[0])/2,my=(q[1]+r[1])/2, h=Math.atan2(r[1]-q[1],r[0]-q[0]);for(const s of [-1,1])links.push(box(ch,'Má xích',[mx,my,cp+s*(i%2? .0056:.0041)],[Math.hypot(r[0]-q[0],r[1]-q[1])+.003,.0056,.0017],chain,[0,0,h]));links.push(rod(ch,'Con lăn',[q[0],q[1],cp-.0063],[q[0],q[1],cp+.0063],.0032,pin,8));}
 batch(ch,'Xích kín: má, con lăn và chốt',links);
 const mounts=group('Cụm đỡ trục và phanh');
 for(const s of [-1,1]){
  rod(mounts,'Gối đỡ vòng bi',[.76,.325,s*.29],[.76,.325,s*.352],.036,iron,18);
  box(mounts,'Bản tai treo',[.76,.421,s*.32],[.074,.182,.038],teal);
  for(const k of [-1,1])rod(mounts,'Bu-lông bích',[.76+k*.031,.38,s*.295],[.76+k*.031,.38,s*.348],.009,silver,6);
  rod(mounts,'Moay-ơ có mặt bích',[.76,.325,s*.50],[.76,.325,s*.583],.033,iron,18);
  rod(mounts,'Ê-cu bánh sau',[.76,.325,s*.581],[.76,.325,s*.604],.018,silver,6);
 }
 rod(mounts,'Tang phanh trục sau',[.76,.325,.342],[.76,.325,.405],.057,iron,32);
 rod(mounts,'Mặt phanh ép gân',[.76,.325,.405],[.76,.325,.423],.050,silver,28);
 rod(mounts,'Cần cam phanh',[.783,.303,.417],[.821,.405,.417],.007,iron);
 rod(mounts,'Tang phanh bánh trước trái',[-1.02,.325,-.050],[-1.02,.325,-.025],.043,iron,24);
 rod(mounts,'Ê-cu bánh trước trái',[-1.02,.325,-.062],[-1.02,.325,-.044],.017,silver,6);
 rod(mounts,'Cần cam trước',[-1.024,.329,-.050],[-.990,.404,-.052],.006,silver);
 const controls=group('Cần phanh, cáp bọc và chặn vỏ cáp');
 for(const s of [-1,1]){rod(controls,'Đai giữ cần phanh',[-.775,1.026,s*.204],[-.798,1.033,s*.202],.019,iron);
  tube(controls,'Tay bóp phanh',[[-.776,1.028,s*.212],[-.795,1.004,s*.240],[-.756,.999,s*.259],[-.705,1.012,s*.256]],.0061,silver,14,7);
  sph(controls,'Đầu tay bóp',[-.705,1.012,s*.256],[.008,.008,.007],silver);
 }
 tube(controls,'Dây phanh trước',[[-.786,1.02,-.195],[-.919,.996,-.156],[-.966,.825,-.099],[-.952,.619,-.064],[-.988,.45,-.054],[-.990,.404,-.052]],.0042,wire,30);
 tube(controls,'Dây phanh sau',[[-.787,1.026,.20],[-.901,.982,.125],[-.905,.852,.075],[-.635,.462,.093],[-.28,.272,.148],[.44,.351,.249],[.79,.445,.376],[.821,.405,.417]],.0049,wire,41);
 for(const [a,b] of [[[-.713,.527,.068],[-.692,.506,.077]],[[.42,.362,.240],[.444,.365,.250]]])rod(controls,'Đầu chặn cáp',a,b,.007,silver,8);
 const w=group('Thùng gỗ, bản lề và chốt');
 const W=['#a26c3c','#90643e','#ad7848','#9d6a3c','#b1814f','#8d6039','#a87949','#98663c'].map((c,i)=>mat('Gỗ dọc ván '+(i+1),c,.78,.01));
 let ctr=0; rgb(o=>/^Ván /.test(o.name)? W[ctr++%W.length] : null);
 const rivets=[], details=[], grain=[];
 const l=new T.Color('#794721'), light=new T.Color('#b99161');
 const grainDark=mat('Xước dọc gỗ sẫm','#7e542e',.86), grainLight=mat('Sợi gỗ nhạt','#b98856',.85);
 const rand=i=>((Math.sin(i*77.31+.12)*17383.516)%1+1)%1;
 for(let i=0;i<8;i++){
  const Z=(i-3.5)*.107;
  for(const X of [.247,1.269]) rivets.push(rod(w,'Đầu vít chìm',[X,.570,Z],[X,.574,Z],.0057,iron,12));
  for(let j=0;j<5;j++){const j0=j+5*i,s=rand(j0),u=.21+s*.77, vv=Z+(rand(j0+145)-.5)*.065, e=u+.04+rand(j0+72)*.2;grain.push(tube(w,'Vân nổi mòn',[ [u,.5724,vv],[u+(e-u)*.33,.5725,vv+.0015],[u+(e-u)*.7,.5725,vv-.0022],[e,.5724,vv+.0007]],.00048,j%3?grainDark:grainLight,8,4));}
 }
 for(const s of [-1,1]){
  details.push(box(w,'Nẹp đầu thành',[1.374,.65,s*.382],[.015,.17,.061],teal));
  for(const y0 of [.602,.688,.725]) rivets.push(rod(w,'Đinh tán nẹp',[1.379,y0,s*.381],[1.387,y0,s*.381],.0083,silver,12));
  details.push(box(w,'Bản lá lề cửa hậu',[1.381,.583,s*.265],[.018,.067,.065],iron));
  details.push(rod(w,'Ống bản lề',[1.389,.571,s*.300],[1.389,.571,s*.230],.012,iron,12)); 
  details.push(rod(w,'Chốt khóa cửa hậu',[1.384,.709,s*.413],[1.390,.709,s*.375],.008,silver));
  details.push(box(w,'Đèn phản quang sau',[1.379,.512,s*.378],[.028,.041,.082],wire));
  details.push(box(w,'Mặt phản quang',[1.397,.512,s*.378],[.013,.033,.073],red));
 }
 batch(w,'Đầu vít và đinh tán',rivets);batch(w,'Bản lề và kẹp thùng',details);batch(w,'Vân dọc nhẹ trên sàn',grain);
 const tires=group('Hông lốp và đường phân lớp vành');const tt=[];
 const rubbed=mat('Cao su hông lốp','#242625',.83), tread=mat('Cao su mặt lăn mòn','#262825',.80);
 for(const [X,Y,Z] of [[-1.02,.325,0],[.76,.325,.55],[.76,.325,-.55]]){
  for(const s of [-1,1]) {tt.push(tor(tires,'Đường chỉ hông',[X,Y,Z+s*.0194],.307,.00135,rubbed,z,64));
   for(let i=0;i<44;i++){const t=2*P*i/44;const a=.0053*s; const rr0=.322;tt.push(box(tires,'Gai xiên chìm',[X+rr0*Math.cos(t),Y+rr0*Math.sin(t),Z+s*.0096],[.0033,.014,.011],tread,[.28*s,0,t]));}
  }
 }
 batch(tires,'Hông và gai lốp',tt);
 return root;
}

function fitKit(T,K){
 const {v,mesh,x,y,z,box}=K;
 const rr=(a,b,r)=>{
  const sh=new T.Shape(), ax=a/2,by=b/2;
  sh.moveTo(-ax+r,-by);sh.lineTo(ax-r,-by);sh.absarc(ax-r,-by+r,r,-Math.PI/2,0,false);sh.lineTo(ax,by-r);sh.absarc(ax-r,by-r,r,0,Math.PI/2,false);
  sh.lineTo(-ax+r,by);sh.absarc(-ax+r,by-r,r,Math.PI/2,Math.PI,false);sh.lineTo(-ax,-by+r);sh.absarc(-ax+r,-by+r,r,Math.PI,Math.PI*1.5,false);sh.closePath();return sh;
 };
 function rounded(g,n,p,d,corner,m,bend=.0018){
  const R=Math.min(corner,d[1]*.493,d[2]*.493),B=Math.min(bend,R*.50,d[0]/4);
  const geo=new T.ExtrudeGeometry(rr(d[2]-B*2,d[1]-B*2,R-B),{curveSegments:5,steps:1,depth:d[0]-B*2,bevelEnabled:true,bevelSize:B,bevelThickness:B,bevelSegments:2});
  geo.translate(0,0,-(d[0]-B*2)/2);geo.rotateY(Math.PI/2);return mesh(g,n,geo,m,p);
 }
 function sheet(g,n,p,points,depth,m,bevel=.002){
  const s=new T.Shape();s.moveTo(...points[0]);for(const c of points.slice(1))s.lineTo(...c);s.closePath();const geo=new T.ExtrudeGeometry(s,{steps:1,depth:depth-2*bevel,bevelEnabled:true,bevelSize:bevel,bevelThickness:bevel,bevelSegments:2,curveSegments:2});geo.translate(0,0,-(depth-2*bevel)/2);
  return mesh(g,n,geo,m,p);
 }
 function patch(g,n,p,vertices,ids,uv,m){
  const q=new T.BufferGeometry();q.setAttribute('position',new T.Float32BufferAttribute(vertices.flat(),3));q.setAttribute('uv',new T.Float32BufferAttribute(uv.flat(),2));q.setIndex(ids);q.computeVertexNormals();return mesh(g,n,q,m,p);
 }
 function ribbon(g,n,p,rows,th,m){
   const xyz=[],ij=[],uv=[];const N=rows.length,B=rows[0].length;
   for(const [j,row] of rows.entries())for(const [i,q] of row.entries()){xyz.push(q);uv.push([j/(N-1),i/(B-1)]);}
   for(const [j,row] of rows.entries())for(const [i,q] of row.entries()){xyz.push([q[0],q[1]-th,q[2]]);uv.push([j/(N-1),i/(B-1)]);}
   const tri=(a,b,c,d)=>ij.push(a,b,c,a,c,d);
   for(let j=0;j<N-1;j++)for(let i=0;i<B-1;i++){
    const a=j*B+i,b=a+B,offset=N*B;tri(a,a+1,b+1,b);tri(a+offset,b+offset,b+1+offset,a+1+offset);
   }
   const cap=(a,b)=>tri(a,b,b+N*B,a+N*B);
   for(let j=0;j<N-1;j++){cap(j*B,(j+1)*B);cap((j+1)*B+B-1,j*B+B-1);}
   for(let i=0;i<B-1;i++){cap(i+1,i);cap((N-1)*B+i,(N-1)*B+i+1);}
   return patch(g,n,p,xyz,ij,uv,m);
 }
 return {rounded,sheet,patch,ribbon};
}

export function build(T,id,{basic=false}={}){
 const root=previousBuild(T,id,{basic}),K=repairKit(T,root,basic),F=fitKit(T,K);
 const {z,y,x,mat,box,group,rod,tor,sph,tube,batch,cut}=K;
 cut(/^(Ván sàn \d+|Ván mạn|Ván đầu|Đầu vít và đinh tán|Bản lề và kẹp thùng|Vân dọc nhẹ trên sàn|Nẹp thép)$/);
 const bed=group('Thùng: từng tấm ván xẻ, thành và cửa lật');
 const join=group('Thùng: bản mã góc, bản lề và khóa cửa hậu');
 const oak=['#a67243','#a8784c','#96663e','#ac7b4b','#a57248','#98663c','#a16e43','#ab7950'].map((c,i)=>mat('Gỗ nâu dọc thớ '+(i+1),c,.79));
 const green=mat('Thép sơn xanh cũ','#2f594b',.64,.18), iron=mat('Thép rèn đen','#55594e',.66,.31), zinc=mat('Thép mạ đầu ốc','#a0a296',.54,.51), brass=mat('Chốt thép ngả vàng','#8e7b58',.56,.42), red=mat('Phản quang đỏ','#9f372d',.45), rubber=mat('Đế đèn cao su','#292d2a',.82);
 for(let i=0;i<8;i++){
  const Z=(i-3.5)*.107, c=.7625, half=.5933, W=.1024, raf=[];
  for(let j=0;j<=14;j++){
   const f=j/14,u=-half+f*2*half, pin=.0009*Math.sin(j*.78+i*1.77)+.0006*Math.sin((j+i)*1.29);
   const off=.0013*Math.sin(f*2.4+i*.77)*Math.sin(Math.PI*f), pitch=.0011*Math.sin(f*4.9+i*.95);
   const camber=.0019*(Math.sin(i*1.41)+1.17)*(Math.sin(f*Math.PI*.92)+.25)/1.9;
   const cutRight=(j===14?.001+.0010*(i%3):0), cutLeft=(j===0?.001+.0005*((i+1)%3):0);
   const widths=[-.5,-.470,-.209,.22,.471,.5];
   const caps=[-.00165,-.00028,.00018,.00035,-.00032,-.00158];
   raf.push(widths.map((w,k)=>[u+cutLeft*(1+.5*w)-cutRight*(1-.4*w),.0015+camber+caps[k]+pitch*w,off+w*(W+pin)]));
  }
  F.ribbon(bed,'Ván sàn riêng cạnh xẻ '+(i+1),[c,.571,Z],raf,.031,oak[i]);
 }
 const cutFace=(n,p,l,w,rot,mt,cfg)=>{
  const rows=[];
  for(let j=0;j<=12;j++){
   const u=j/12, x=-l/2+u*l, raw=.00105*Math.sin(.67*j+cfg)+.00065*Math.sin(j*1.33+cfg);const dr=.0020*Math.sin(u*Math.PI)*Math.cos(cfg);
   rows.push([-.5,-.467,-.19,.19,.467,.5].map((a,k)=>[x+((j===0?.001:0)-(j===12?.0012:0))*(1+.9*a),dr+((k===0||k===5)?-.0017:k===1||k===4?-.0005:0),a*(w+raw)]));
  }
  const q=F.ribbon(bed,n,p,rows,.022,mt);q.quaternion.copy(rot);return q;
 };
 const R=(yaw,r)=>new T.Quaternion().setFromAxisAngle(y,yaw).multiply(new T.Quaternion().setFromAxisAngle(x,r));
 for(const s of [-1,1])for(let i=0;i<2;i++)
  cutFace('Ván mạn xẻ riêng '+s+'-'+i,[.765,.615+.091*i,s*.452],1.196,.084,R(0,s*Math.PI/2),oak[(i*3+(s+1)/2+2)%8],i+s*3);
 for(const s of [-1,1])for(let i=0;i<2;i++)
  cutFace((s>0?'Ván cửa hậu':'Ván vách đầu')+' '+(i+1),[s>0?1.374:.155,.615+.091*i,0],.886,.084,R(Math.PI/2,s*Math.PI/2),oak[(i*3+(s+1)/2+5)%8],i+s*5);
 for(const s of [-1,1]){
  const Z=s*.452;
  for(const X of [.208,.764,1.328]){
   box(join,'Bản đứng ghim thành',[X,.65,Z+s*.0025],[.029,.204,.010],green);
   if(X!==.764){const Xo=X<.4? .152:1.377;
    const outline=[[-.031,-.089],[.030,-.089],[.030,.087],[.019,.097],[-.019,.097],[-.031,.084]];
    F.sheet(join,'Mã góc chữ L nhìn mặt đầu',[Xo,.645,s*.419],outline,.007,iron,.0011).rotateY(Math.PI/2);
   }
   for(const yy of [.584,.637,.696,.729])rod(join,'Đầu đinh mũ bán cầu',[X,yy,Z+s*.0048],[X,yy,Z+s*.0103],.0059,zinc,10,.0036);
  }
  const PZ=s*.272;
  F.sheet(join,'Lá bản lề trên cửa hậu',[1.379,.611,PZ],[[-.055,-.035],[.055,-.035],[.051,.023],[.024,.031],[-.024,.031],[-.051,.023]],.008,iron,.0012).rotateY(Math.PI/2);
  for(const [a,b] of [[-.046,-.018],[-.017,.017],[.018,.046]])rod(join,'Đốt bản lề cuộn',[1.386,.577,PZ+a],[1.386,.577,PZ+b],.009,iron,14);
  rod(join,'Chốt xuyên bản lề',[1.386,.577,PZ-.051],[1.386,.577,PZ+.051],.0048,zinc,11);
  for(const dz of [-.032,.032])rod(join,'Đinh tán lá bản lề',[1.378,.620,PZ+dz],[1.386,.620,PZ+dz],.0062,zinc,9,.004);
  F.sheet(join,'Đế móc khóa cửa lật',[1.383,.711,s*.418],[[-.039,-.017],[.031,-.017],[.041,0],[.034,.019],[-.034,.019]],.008,green,.0012).rotateY(Math.PI/2);
  tube(join,'Thanh khóa gài lật',[[1.384,.719,s*.456],[1.394,.727,s*.431],[1.390,.722,s*.404],[1.395,.714,s*.395]],.0058,brass,17,8);
  rod(join,'Bản chốt gài cửa lật',[1.394,.704,s*.398],[1.394,.728,s*.398],.008,iron,12);
  box(join,'Lưng đèn phản quang',[1.379,.512,s*.378],[.028,.041,.082],rubber);
  F.rounded(join,'Phản quang đỏ đuôi xe',[1.397,.512,s*.378],[.013,.033,.073],.008,red,.0018);
 }
 // Second-pass fit: closes the old front daylight slit and anchors the end grain to the chassis.
 const sill=[[-.015,-.021],[.021,-.021],[.021,.013],[.014,.019],[-.013,.019]];
 F.sheet(join,'Tấm kê chân vách chặn khe đầu thùng',[.169,.551,0],sill,.844,oak[3],.0023);
 const tight=[[-.029,-.014],[.032,-.014],[.032,.010],[.024,.016],[-.029,.016]];
 F.sheet(join,'Nắp đỡ mép cửa lật khi đóng',[1.351,.547,0],tight,.842,oak[1],.0018);
 for(const z0 of [-.320,.320])for(const X of [.164,1.352])rod(join,'Vít sập đầu gỗ',[X,.561,z0],[X,.572,z0],.0048,zinc,10,.0033);
 const heads=[];
 for(let i=0;i<8;i++){
  const Z=(i-3.5)*.107;
  for(const X of [.251,1.271]){
   const y0=.5745+.0010*Math.sin(i*1.28+X);
   heads.push(rod(join,'Vít chìm xuống đà ngang',[X,y0-.003,Z],[X,y0+.0013,Z],.0041,iron,11,.0026));
  }
 }
 batch(join,'Vít chìm lắp thùng xuống đà',heads);
 return root;
}
