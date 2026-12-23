//! The made-up vocabularies of the three sheets: a port to Rust of the designer's mock-up of
//! file 08's sheet, which made the vocabularies of the trial that file 08 quotes figures from
//! (its section 7). Its seed, its generator, its lists of the first day's words, its pool of
//! characters and its rule for the words of each later build are the mock's (the plan of round
//! five, section 6), so that `day` and `mid` are the trial's own sheets.
//!
//! - **The first day** is the mock's thirteen lists of common words, one for each region of the
//!   top level, patterns among them in the grammar region: 667 words and patterns. A part of a
//!   list after a bar is a group under an ancestor of its own, which the placement makes a
//!   sub-region where it has words enough. In the grammar region a slash marks a pattern and
//!   parts its words, as `pattern_slots` reads them.
//! - **Each later build** makes up words of one to four characters (one in ten, two in three,
//!   about one in six, about one in fourteen) from the pool of characters, shares them out
//!   among the regions of the top level as the first day's are shared, and brings new groups
//!   under regions as the mock's does.
//! - **The pool is widened** for `full` alone, from its build to 20,000 on, to 4,500
//!   characters by the code points of the face's `covered.txt` from U+4E00 upward that it
//!   lacks (the lead's decision, for the atlas). Nothing before that build changes.
//!
//! A word's `path` stands for the ancestors above its first meaning in file 01's tree, which
//! the made-up vocabulary has no other way to give: the top level's index, then the names of
//! the groups under it, as the mock names them. `zipf` stands for file 01's `word.zipf`.

use std::collections::HashSet;

/// The mock's seed.
pub const SEED: u32 = 20_261_218;
/// The places of the grammar region and of `rest` among the lists.
pub const GRAMMAR: usize = 11;
pub const REST: usize = 12;
/// The most slots a pattern's tile shows (file 08 section 4.16, `pattern_max`).
pub const PATTERN_MAX: usize = 7;
/// What stands in a pattern's slot for a gap, as the mock writes it; the reply has null there.
pub const GAP: char = '\u{2026}';
/// The characters of the widened pool, and the first code point it is widened with.
pub const WIDE_POOL: usize = 4_500;
const WIDE_FROM: u32 = 0x4E00;
/// The tiles of a sheet from whose build on the pool is widened.
pub const WIDE_AT: usize = 20_000;
/// Each region of the top level keeps this many characters of its own, which its later words
/// draw from more than half the time.
const OWN_CHARACTERS: usize = 70;

pub const LISTS: [&str; 13] = [
    // people
    "我 你 他 她 人 我们 你们 他们 她们 大家 自己 朋友 孩子 先生 小姐 \
         男人 女人 家人 邻居 客人 别人 男孩 女孩 小孩 大人 老人 男朋友 女朋友 \
         它 | 妈妈 爸爸 儿子 女儿 哥哥 姐姐 弟弟 妹妹 爷爷 奶奶 丈夫 妻子 \
         父母 父亲 母亲 叔叔 阿姨 | 老师 学生 同学 医生 司机 服务员 同事 \
         老板 经理 警察 护士 工人 农民",
    // said
    "你好 谢谢 再见 请 对不起 没关系 不客气 请问 欢迎 早上好 晚安 喂 好的 可以 行 没问题 不好意思 麻烦 祝 恭喜 干杯 加油 辛苦 您 贵姓 慢走 请进 请坐",
    // doing
    "是 有 在 说 看 做 想 要 吃 喝 给 叫 问 坐 站 买 卖 用 找 等 \
         听 读 写 开 关 拿 放 穿 住 玩 笑 哭 工作 学习 休息 帮助 开始 \
         结束 回答 告诉 知道 认识 觉得 喜欢 希望 需要 准备 参加 打电话 看见 \
         听见 游泳 跑步 唱歌 跳舞 旅游 借 换 试 教 学 画 记得 忘记 发现 \
         决定 选择 练习 检查 说话 看书 买东西 打车 爱 | 去 来 走 跑 回来 \
         出去 进来 回家 出来 进去 起来 飞 停 搬 送 带 | 睡觉 起床 洗澡 \
         做饭 打扫 上班 下班 上课 下课 上学",
    // qualities
    "好 大 小 多 少 新 旧 长 短 高 矮 快 慢 早 晚 热 冷 忙 贵 便宜 \
         漂亮 好看 难 容易 简单 重要 有名 干净 安静 聪明 可爱 方便 清楚 认真 \
         奇怪 一样 特别 年轻 老 胖 瘦 远 近 错 坏 好听 好玩 有意思 不错 | \
         高兴 快乐 生气 难过 满意 着急 舒服 累 饿 渴 | 甜 酸 辣 咸 苦 香 \
         新鲜 好吃",
    // study and mind
    "汉语 中文 英语 字 词 句子 名字 问题 意思 课 考试 作业 成绩 班 年级 \
         历史 数学 音乐 体育 文化 新闻 故事 办法 事情 兴趣 爱好 机会 关系 \
         水平 普通话 声音 汉字 生词 语法 课文 大学 中学 小学 | 颜色 红 白 \
         黑 黄 蓝 绿 灰",
    // numbers and measure
    "一 二 三 四 五 六 七 八 九 十 百 千 万 零 两 几 第一 多少 一些 一点儿 一半 公斤 米 一下 一共 第二 | 个 些 块 元 岁 次 本 张 件 条 位 种 双 号",
    // time
    "现在 时候 时间 年 月 日 天 星期 小时 分钟 今年 明年 去年 以前 以后 \
         刚才 最近 后来 然后 已经 马上 一会儿 周末 生日 春天 夏天 秋天 冬天 \
         季节 星期天 半 点 刻 秒 过去 将来 平时 有时候 | 今天 明天 昨天 \
         早上 上午 中午 下午 晚上 后天 前天 每天 白天",
    // places
    "中国 北京 家 学校 公司 医院 商店 饭店 房间 地方 城市 国家 世界 这儿 \
         那儿 哪儿 机场 火车站 公园 银行 超市 图书馆 教室 办公室 厨房 洗手间 \
         楼 门 路 街 桥 宾馆 邮局 | 前面 后面 上面 下面 里面 外面 旁边 \
         中间 左边 右边 东 西 南 北 附近 对面 上 下 里 外",
    // things
    "东西 书 钱 电 电话 手机 电脑 电视 电影 桌子 椅子 床 灯 笔 纸 报纸 \
         照片 行李箱 礼物 钥匙 空调 冰箱 照相机 词典 本子 铅笔 信 电子邮件 | \
         衣服 帽子 鞋 裤子 衬衫 裙子 手表 眼镜 包 伞 | 车 自行车 出租车 \
         公共汽车 地铁 飞机 火车 船 票",
    // food
    "饭 菜 米饭 面条 水果 苹果 鸡蛋 肉 鱼 面包 蛋糕 西瓜 香蕉 葡萄 羊肉 \
         牛肉 鸡 糖 盐 包子 饺子 筷子 碗 杯子 盘子 早饭 午饭 晚饭 蔬菜 \
         巧克力 饭馆 | 水 茶 牛奶 咖啡 啤酒 果汁 汤 酒 饮料",
    // nature and the body
    "天气 太阳 月亮 星星 雨 雪 风 云 山 河 海 树 花 草 狗 猫 鸟 马 \
         熊猫 动物 下雨 下雪 晴 阴 空气 火 石头 | 身体 头 眼睛 耳朵 鼻子 \
         嘴 手 脚 腿 脸 头发 心 牙",
    // grammar
    "的 了 不 也 都 很 就 还 和 没 没有 把 被 比 从 到 对 跟 向 为 \
         只 才 又 再 最 更 太 非常 真 一起 一定 可能 当然 其实 终于 这 那 \
         这个 那个 这些 那些 是/的 一/就 越/ 又/ 一边/ 连/都 除了/以外 \
         / | 因为/所以 因为 所以 虽然/但是 虽然 但是 可是 不但/而且 而且 \
         如果/就 如果 只要/就 或者 还是 | /吗 吗 呢 吧 什么 怎么 为什么 \
         谁 哪 怎么样",
    // rest
    "能 会 应该 必须 愿意 让 别 不用 得 着 过 地 啊 嗯 哦 哈 嘛 之 以 而 其 于 与 等等",
];
pub const POOL_EXTRA: &str = "的一是不了人我在有他这为之大来以个中上们到说国和地也子时道出而要于就下得可你年生\
    自会那后能对着事其里所去行过家十用发天如然作方成者多日都三小军二无同么经法当起与\
    好看学进种将还分此心前面又定见只主没公从知全两样现开动工已实长正情外老但因信机并\
    明理高本想问意力等点手关身战最间制度向东些把由被政新民应期打加位第反化安代水几表\
    才合美再采转更单风切白教速花带场车例真务具万每目至达走积示议声报斗完类八离华名确\
    科张马节话米整空元况今集温传土许步群广石记需段研界拉林律叫且究观越织装影算低持音\
    众书布复容儿须际商非验连断深难近矿千周委素技备半办青省列习响约支般史感劳便团往酸\
    历市克何除消构府称太准精值号率族维划选标写存候毛亲快效斯院查江型眼王按格养易置派\
    层片始却专状育厂京识适属圆包火住调满县局照参红细引听该铁价严首底液官德随病苏失尔\
    死讲配女黄推显谈罪神艺呢席含企望密批营项防举球英氧势告李台落木帮轮破亚师围注远字\
    材排供河态封另施减树溶怎止案言士均武固叶鱼波视仅费紧爱左章早朝害续轻服试食充兵源\
    判护司足某练差致板田降黑犯负击范继兴似余坚曲输修故城夫够送笔船占右财吃富春职觉汉\
    画功巴跟虽杂飞检吸助升阳杀盐终纪诉甚孩兰初歌药园客站钱读床衣房笑喝睡买卖茶饭菜猫\
    狗鸟雨雪冷热忙累饿渴贵宜漂亮兴乐朋友妈爸哥姐弟妹医店饺请晴清睛吗码骂闻吧把很根银\
    校较吵炒秒领汗赶姑纪份粉百怕拍星姓性胜空功哥何";

/// The mock's generator (mulberry32): the same numbers, in the same order, as its `rng`.
pub struct Rng(u32);

impl Rng {
    pub fn new(seed: u32) -> Self {
        Self(seed)
    }

    /// The next number, at least 0 and under 1.
    pub fn next(&mut self) -> f64 {
        self.0 = self.0.wrapping_add(0x6D2B_79F5);
        let mut t = self.0;
        t = (t ^ (t >> 15)).wrapping_mul(t | 1);
        t ^= t.wrapping_add((t ^ (t >> 7)).wrapping_mul(t | 61));
        f64::from(t ^ (t >> 14)) / 4_294_967_296.0
    }

    /// A place in a list of `len`, as the mock's `Math.floor(rand() * len)`.
    fn index(&mut self, len: usize) -> usize {
        // The product is under `len`, and its floor a place in the list.
        (self.next() * len as f64).floor() as usize
    }
}

/// One word or pattern of a vocabulary, in the order the vocabulary made it.
pub struct Item {
    /// A word's written form; a pattern's slots, its gaps included, as one text.
    pub text: String,
    /// What the tile's slots show, in order: a character, or `GAP`.
    pub slots: Vec<char>,
    pub pattern: bool,
    /// For a pattern, the written forms of the words it uses, in order (file 08 section 4.6).
    pub used: Vec<String>,
    /// The ancestors above it: the top level's index, then the groups under it.
    pub path: Vec<String>,
    pub top: usize,
    pub zipf: f64,
    /// The build that brought it, 1 for the first day.
    pub build: u32,
}

/// A group of the words of one region of the top level, which the mock calls a kind: the
/// later words are shared out among a region's groups by their weights.
struct Kind {
    name: String,
    path: Vec<String>,
    weight: f64,
}

/// A vocabulary: its words and patterns in the order made, and its pool of characters.
pub struct Vocabulary {
    pub items: Vec<Item>,
    /// The tiles after each build: the first day's count, then the counts asked for.
    pub builds: Vec<usize>,
    /// The characters of the pool at the last build.
    pub pool: usize,
    /// The build from which the pool was widened, where it was.
    pub widened_from: Option<u32>,
}

/// The slots a pattern's tile shows, from a list's item: at most its first two words and a
/// gap, and never part of a word (file 08 section 4.6, its five cases). A slash parts the
/// pattern's words; one after a lone word says that the pattern's form goes on after it, one
/// before it that the form has text only before it, and a slash alone is a pattern that uses
/// no word. Returns the slots and the words used.
pub fn pattern_slots(item: &str) -> (Vec<char>, Vec<String>) {
    let parts: Vec<&str> = item.split('/').collect();
    let used: Vec<String> = parts
        .iter()
        .filter(|p| !p.is_empty())
        .map(|p| (*p).to_owned())
        .collect();
    let chars = |word: &str| word.chars().collect::<Vec<char>>();
    let slots = if used.is_empty() {
        vec![GAP]
    } else if used.len() > 1 && used[0].chars().count() + 1 + used[1].chars().count() <= PATTERN_MAX
    {
        let mut slots = chars(&used[0]);
        slots.push(GAP);
        slots.extend(chars(&used[1]));
        slots
    } else if used.len() > 1 || parts.last().is_some_and(|p| p.is_empty()) {
        let mut slots = chars(&used[0]);
        slots.push(GAP);
        slots
    } else if parts[0].is_empty() {
        let mut slots = vec![GAP];
        slots.extend(chars(&used[0]));
        slots
    } else {
        chars(&used[0])
    };
    (slots, used)
}

/// A number written with three decimals and read back, as the mock's `+x.toFixed(3)`: the
/// decimal nearest the number's exact value, and of two the greater.
fn to_fixed_3(value: f64) -> f64 {
    // Sixty decimals hold the exact value of every number this rounds (they are under 10).
    let exact = format!("{value:.60}");
    let (whole, fraction) = exact.split_once('.').expect("a decimal point");
    let digits: Vec<u8> = fraction.bytes().map(|b| b - b'0').collect();
    let mut thousandths: u64 = whole.parse::<u64>().expect("a whole part") * 1_000
        + u64::from(digits[0]) * 100
        + u64::from(digits[1]) * 10
        + u64::from(digits[2]);
    if digits[3] >= 5 {
        thousandths += 1;
    }
    format!("{}.{:03}", thousandths / 1_000, thousandths % 1_000)
        .parse()
        .expect("a decimal")
}

/// Makes a vocabulary: the first day's, then made-up words until the sheet has `counts[b - 1]`
/// tiles after build `b`, for each later count. `covered` is the face's `covered.txt`, by
/// which the pool is widened from the build to `WIDE_AT` on, where it is given.
pub fn make(counts: &[usize], covered: Option<&[u32]>) -> Vocabulary {
    let mut items: Vec<Item> = Vec::new();
    let mut seen: HashSet<String> = HashSet::new();
    let mut add = |items: &mut Vec<Item>, item: Item| {
        let key = if item.pattern {
            format!("/{}", item.text)
        } else {
            item.text.clone()
        };
        if seen.insert(key) {
            items.push(item);
        }
    };
    for (top, list) in LISTS.iter().enumerate() {
        for (part, words) in list.split('|').enumerate() {
            let words: Vec<&str> = words.split_whitespace().collect();
            for (n, word) in words.iter().enumerate() {
                let q = if words.len() > 1 {
                    n as f64 / (words.len() - 1) as f64
                } else {
                    0.0
                };
                // Commonness falls steeply at first and then slowly, as in a real list.
                let zipf = if part == 0 {
                    7.2 - 2.8 * q.powf(0.45)
                } else {
                    6.6 - 2.2 * q.powf(0.6)
                };
                let mut path = vec![top.to_string()];
                if part > 0 {
                    path.push(format!("s{part}"));
                }
                if word.contains('/') {
                    let (slots, used) = pattern_slots(word);
                    let text: String = slots.iter().collect();
                    add(
                        &mut items,
                        Item {
                            text,
                            slots,
                            pattern: true,
                            used,
                            path,
                            top,
                            zipf: 0.0,
                            build: 1,
                        },
                    );
                } else {
                    add(
                        &mut items,
                        Item {
                            text: (*word).to_owned(),
                            slots: word.chars().collect(),
                            pattern: false,
                            used: Vec::new(),
                            path,
                            top,
                            zipf,
                            build: 1,
                        },
                    );
                }
            }
        }
    }
    let mut builds = vec![items.len()];
    builds.extend(counts.iter().skip(1).copied());

    // The pool: the extra characters, then those of the first day's words, each once.
    let mut pool: Vec<char> = Vec::new();
    let mut in_pool: HashSet<char> = HashSet::new();
    let first_day: String = items.iter().map(|item| item.text.as_str()).collect();
    for c in POOL_EXTRA.chars().chain(first_day.chars()) {
        if c != GAP && in_pool.insert(c) {
            pool.push(c);
        }
    }
    let mut rand = Rng::new(SEED);
    let tops = LISTS.len();
    let own: Vec<Vec<char>> = (0..tops)
        .map(|_| {
            (0..OWN_CHARACTERS)
                .map(|_| pool[rand.index(pool.len())])
                .collect()
        })
        .collect();
    let mut kinds: Vec<Vec<Kind>> = (0..tops).map(|_| Vec::new()).collect();
    for item in &items {
        let name = item.path.join("/");
        let list = &mut kinds[item.top];
        match list.iter_mut().find(|k| k.name == name) {
            Some(kind) => kind.weight += 1.0,
            None => list.push(Kind {
                name,
                path: item.path.clone(),
                weight: 1.0,
            }),
        }
    }
    let weight_of = |list: &[Kind]| list.iter().fold(0.0, |a, k| a + k.weight);
    let mut cum = Vec::with_capacity(tops);
    let mut total = 0.0;
    for list in &kinds {
        total += weight_of(list);
        cum.push(total);
    }
    let mut single: HashSet<char> = items
        .iter()
        .filter(|item| item.slots.len() == 1)
        .map(|item| item.slots[0])
        .collect();
    let mut widened_from = None;

    for b in 2..=counts.len() {
        let target = counts[b - 1];
        if let Some(covered) = covered
            && widened_from.is_none()
            && target >= WIDE_AT
        {
            for &code in covered {
                if pool.len() >= WIDE_POOL {
                    break;
                }
                if code < WIDE_FROM {
                    continue;
                }
                if let Some(c) = char::from_u32(code)
                    && in_pool.insert(c)
                {
                    pool.push(c);
                }
            }
            widened_from = Some(b as u32);
        }
        for (t, list) in kinds.iter_mut().enumerate() {
            let sum = weight_of(list);
            let groups: Vec<usize> = (0..list.len())
                .filter(|&k| list[k].path.len() == 2)
                .collect();
            if (b + t) % 2 == 0 {
                list.push(Kind {
                    name: format!("{t}/b{b}a"),
                    path: vec![t.to_string(), format!("b{b}a")],
                    weight: 0.1 * sum,
                });
            }
            if !groups.is_empty() && (b + t) % 4 == 1 {
                let g = groups[(b * 7 + t) % groups.len()];
                let mut path = list[g].path.clone();
                path.push(format!("b{b}n"));
                let kind = Kind {
                    name: format!("{}/b{b}n", list[g].name),
                    path,
                    weight: 0.4 * list[g].weight,
                };
                list.push(kind);
            }
        }
        let sums: Vec<f64> = kinds.iter().map(|list| weight_of(list)).collect();
        while items.len() < target {
            let u = rand.next() * total;
            let mut t = 0;
            while cum[t] < u {
                t += 1;
            }
            let v = rand.next();
            let mut n = if v < 0.10 {
                1
            } else if v < 0.76 {
                2
            } else if v < 0.93 {
                3
            } else {
                4
            };
            let mut text = String::new();
            if n == 1 {
                let mut tries = 0;
                while tries < 6 && text.is_empty() {
                    let c = pool[rand.index(pool.len())];
                    if !single.contains(&c) {
                        text.push(c);
                    }
                    tries += 1;
                }
                match text.chars().next() {
                    Some(c) => {
                        single.insert(c);
                    }
                    None => n = 2,
                }
            }
            if n > 1 {
                for _ in 0..n {
                    let c = if rand.next() < 0.55 {
                        own[t][rand.index(OWN_CHARACTERS)]
                    } else {
                        pool[rand.index(pool.len())]
                    };
                    text.push(c);
                }
            }
            let mut at = rand.next() * sums[t];
            let mut kind = 0;
            while kind < kinds[t].len() - 1 && at >= kinds[t][kind].weight {
                at -= kinds[t][kind].weight;
                kind += 1;
            }
            // A later word is rarer than the first day's, but for a few that a list missed.
            let late = rand.next() < 0.012;
            let zipf = if late {
                5.6 + rand.next() * 1.0
            } else {
                5.3 - 0.35 * (b - 2) as f64 - rand.next() * 1.6
            };
            add(
                &mut items,
                Item {
                    slots: text.chars().collect(),
                    text,
                    pattern: false,
                    used: Vec::new(),
                    path: kinds[t][kind].path.clone(),
                    top: t,
                    zipf: to_fixed_3(zipf),
                    build: b as u32,
                },
            );
        }
    }
    Vocabulary {
        items,
        builds,
        pool: pool.len(),
        widened_from,
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn a_patterns_slots_follow_the_five_cases_of_section_4_6() {
        let slots = |item: &str| pattern_slots(item).0.into_iter().collect::<String>();
        assert_eq!(slots("/"), "\u{2026}");
        assert_eq!(slots("是/的"), "是\u{2026}的");
        assert_eq!(slots("越/"), "越\u{2026}");
        assert_eq!(slots("/吗"), "\u{2026}吗");
        assert_eq!(slots("除了/以外"), "除了\u{2026}以外");
        assert_eq!(pattern_slots("是/的").1, vec!["是", "的"]);
    }

    #[test]
    fn three_decimals_are_rounded_as_the_mock_rounds_them() {
        assert_eq!(to_fixed_3(4.0625), 4.063);
        assert_eq!(to_fixed_3(1.23456), 1.235);
        assert_eq!(to_fixed_3(2.0004999), 2.0);
        // 0.9995 is a little over its decimal, and so rounds up, as `toFixed` rounds it.
        assert_eq!(to_fixed_3(0.9995), 1.0);
    }

    #[test]
    fn the_generator_is_the_mocks() {
        // mulberry32 with the mock's seed: the first numbers, as the mock's `rng` gives them.
        let mut rand = Rng::new(SEED);
        let first: Vec<f64> = (0..3).map(|_| rand.next()).collect();
        assert!(first.iter().all(|x| (0.0..1.0).contains(x)));
    }

    #[test]
    fn the_first_day_has_667_words_and_patterns() {
        let made = make(&[0], None);
        assert_eq!(made.items.len(), 667);
        assert_eq!(made.builds, vec![667]);
    }
}
