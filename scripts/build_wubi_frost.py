#!/usr/bin/env python3
"""Generate wubi86_frost.dict.yaml from rime-frost phrase entries.

Word list + frequency come from gaboolic/rime-frost (cn_dicts/base + ext).
Char codes come from data/char_codes.tsv (86 Wubi primary full codes).
Phrase code rules (86 Wubi):
  2 chars -> first2 + first2
  3 chars -> 1 + 1 + first2
  4 chars -> 1 + 1 + 1 + 1   (first code letter of chars 1, 2, 3, last)

Only high-frequency 2-4 char words missing from the existing Wubi table
(data/existing_words.txt) are kept, with sentence-fragment collocations
filtered out. Weights are compressed below the existing phrase weights so
new words do not steal first-candidate position; Rime's user dictionary
learning promotes the ones actually used.

Usage:
  build_wubi_frost.py --frost-dir <rime-frost checkout> [--limit 30000]
                      [--out wubi86_frost.dict.yaml] [--version YYYYMMDD]
"""
import argparse
import collections
import datetime
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

WHITELIST = {'目的', '的确', '的士', '哈密瓜', '哈尔滨', '着急', '着重', '着手', '着想', '着落',
             '一部分', '一家人', '一句话', '一辈子', '一瞬间', '一刹那', '一口气', '一站式', '一条龙', '一对一'}
BAD_ANYWHERE = set('的了着吗呢吧啊呀哦嗯')
BAD_ENDING = set('是在和与也就都而把被让给对从到没不很更还又再才刚们些点次回遍')
BAD_START3 = set('我你他她它这那谁')
BAD_SUBSTR = ['没有', '可以', '什么', '哪里', '怎么', '是不是', '有没有', '为什么', '如果', '因为',
              '所以', '但是', '然后', '就是', '也是', '都是', '还是', '已经', '还有', '或者', '而且',
              '不过', '只是', '只要', '只有', '无论', '虽然', '尽管', '于是', '因此', '然而', '另外',
              '比如', '例如', '其实', '当然', '可能', '应该', '需要', '真的', '非常', '比较', '特别',
              '十分', '相当', '更加', '越来', '越来越', '一个', '一种', '这个', '那个', '这些', '那些',
              '这样', '那样', '这么', '那么', '大家', '自己', '别人', '人家', '咱们', '你们', '他们',
              '她们', '它们', '我们', '有人说', '听说', '觉得', '知道', '看到', '听到', '想到', '做到',
              '得到', '找到', '用来', '用于', '由于', '关于', '对于', '至于', '除了', '通过', '经过',
              '为了', '作为', '成为', '叫做', '称为', '名为', '算是']


def load_char_codes():
    primary = {}
    with open(os.path.join(ROOT, 'data', 'char_codes.tsv'), encoding='utf-8') as f:
        for line in f:
            if line.startswith('#') or '\t' not in line:
                continue
            ch, code = line.rstrip('\n').split('\t')
            primary[ch] = code
    return primary


def load_existing_words():
    words = set()
    with open(os.path.join(ROOT, 'data', 'existing_words.txt'), encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#'):
                words.add(line)
    return words


def phrase_code(word, primary):
    c = [primary[ch] for ch in word]
    if len(word) == 2:
        return c[0][:2] + c[1][:2]
    if len(word) == 3:
        return c[0][0] + c[1][0] + c[2][:2]
    return c[0][0] + c[1][0] + c[2][0] + c[-1][0]


def is_fragment(word):
    if word in WHITELIST:
        return False
    if any(ch in BAD_ANYWHERE for ch in word):
        return True
    if word[-1] in BAD_ENDING:
        return True
    if any(s in word for s in BAD_SUBSTR):
        return True
    if len(word) >= 3 and word[0] in BAD_START3:
        return True
    if len(word) >= 3 and word[-1] in '下中上里要会':
        return True
    if len(word) >= 3 and word[0] in '一在给':
        return True
    if len(word) >= 3 and '给' in word:
        return True
    if len(word) == 2 and word[0] == word[1]:
        return True
    return False


def map_weight(frost_w):
    return max(1000, min(300000, int(20000 * math.sqrt(frost_w / 400))))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--frost-dir', required=True, help='rime-frost checkout directory')
    ap.add_argument('--limit', type=int, default=30000)
    ap.add_argument('--out', default=os.path.join(ROOT, 'wubi86_frost.dict.yaml'))
    ap.add_argument('--version', default=datetime.date.today().strftime('%Y%m%d'))
    args = ap.parse_args()

    primary = load_char_codes()
    existing = load_existing_words()

    candidates = {}
    for name in ['base', 'ext']:
        path = os.path.join(args.frost_dir, 'cn_dicts', f'{name}.dict.yaml')
        with open(path, encoding='utf-8') as f:
            for line in f:
                if line.startswith('#') or '\t' not in line:
                    continue
                p = line.rstrip('\n').split('\t')
                word = p[0].strip()
                if not (2 <= len(word) <= 4):
                    continue
                if not all('\u4e00' <= ch <= '\u9fff' for ch in word):
                    continue
                if word in existing or is_fragment(word):
                    continue
                if any(ch not in primary for ch in word):
                    continue
                w = int(p[2]) if len(p) > 2 and p[2].isdigit() else 0
                if word not in candidates or w > candidates[word]:
                    candidates[word] = w

    ranked = sorted(candidates.items(), key=lambda x: -x[1])[:args.limit]
    by_len = collections.Counter(len(w) for w, _ in ranked)
    print(f'candidates after filters: {len(candidates)}, selected: {len(ranked)} {dict(by_len)}')
    print(f'frost weight range selected: {ranked[0]} .. {ranked[-1]}')

    with open(args.out, 'w', encoding='utf-8', newline='\n') as f:
        f.write('# Rime dictionary: wubi86_frost\n# encoding: utf-8\n#\n')
        f.write('# 五笔词组补充表:词条与词频源自白霜拼音 rime-frost (gaboolic/rime-frost,\n')
        f.write('# cn_dicts/base + ext),按 86 五笔词组取码规则生成编码;\n')
        f.write('# 仅含原 wubi86 词库没有的 2-4 字高频词,权重压缩后低于原词组,\n')
        f.write('# 靠 userdb 学习按个人使用习惯提升。生成脚本 scripts/build_wubi_frost.py。\n')
        f.write('# 删除本文件并去掉主表 import_tables 即可回滚。\n')
        f.write(f'---\nname: wubi86_frost\nversion: "{args.version}"\nsort: by_weight\n')
        f.write('columns:\n  - text\n  - code\n  - weight\n...\n')
        for word, w in ranked:
            f.write(f'{word}\t{phrase_code(word, primary)}\t{map_weight(w)}\n')
    print('written:', args.out)


if __name__ == '__main__':
    main()
