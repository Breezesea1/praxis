import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { defineConfig } from '@rspress/core';
import { groups } from './skills';

const repo = 'https://github.com/Breezesea1/praxis';
const catalog = readFileSync('../harness/.agents/CATALOG.md', 'utf8');
const [explicit, automatic] = catalog.split('## Available on demand');
const names = (section: string) =>
  Array.from(section.matchAll(/^- \[([\w-]+)\]\(skills\//gm), match => match[1]);
const manual = names(explicit);
const remaining = new Set([...manual, ...names(automatic)]);

const pages = groups.map(group => {
  const entries = group.items.map(([name, label, prompt]) => {
    if (!remaining.delete(name)) throw new Error('Unknown or duplicate skill: ' + name);
    const mode = manual.includes(name) ? '手动触发' : '自动触发';
    const source = repo + '/blob/main/harness/.agents/skills/' + name + '/SKILL.md';
    return [
      '## ' + name,
      '**' + label + '** · ' + mode + ' · [查看技能定义](' + source + ')',
      '```text\n' + prompt + '\n```',
    ].join('\n\n');
  });
  return {
    routePath: '/skills/' + group.id,
    content: ['# ' + group.title, ...entries].join('\n\n'),
  };
});
if (remaining.size) throw new Error('Missing skill examples: ' + [...remaining].join(', '));

const guide = [
  { text: '快速开始', link: '/' },
  { text: '安装与升级', link: '/guide/install' },
  { text: '项目配置', link: '/guide/setup' },
];
const workflows = [
  { text: '从需求到交付', link: '/workflows/delivery' },
  { text: '排查与修复故障', link: '/workflows/debug' },
  { text: '审查与验收', link: '/workflows/review' },
  { text: '设计与多代理协作', link: '/workflows/agents' },
  { text: '精简指令与纠错', link: '/workflows/improve' },
];

export default defineConfig({
  base: '/praxis/',
  siteOrigin: 'https://breezesea1.github.io',
  lang: 'zh',
  title: 'Praxis',
  description: 'Praxis 使用指南。在 Codex 里怎么拆工单、排查故障、审查代码？这里有常用技能和示例。',
  icon: '/praxis.png',
  logo: '/praxis.png',
  logoText: 'Praxis',
  markdown: { defaultWrapCode: true },
  globalStyles: resolve('styles.css'),
  plugins: [{ name: 'praxis-skill-guides', addPages: () => pages }],
  builderConfig: {
    source: { define: { PRAXIS_MANUAL: JSON.stringify(manual) } },
  },
  themeConfig: {
    darkMode: 'light',
    llmsUI: false,
    nav: [
      { text: '指南', link: '/', activeMatch: '^/$|^/guide/', position: 'left' },
      { text: '工作流', link: '/workflows/delivery', activeMatch: '/workflows/', position: 'left' },
      { text: '技能库', link: '/skills/', activeMatch: '/skills/', position: 'left' },
      { text: '评测', link: '/evaluations', position: 'left' },
    ],
    sidebar: {
      '/': [
        { text: '使用指南', items: guide },
        { text: '常用工作流', items: workflows },
        { text: '参考', items: [
          { text: '技能库', link: '/skills/' },
          { text: '对照评测', link: '/evaluations' },
        ] },
      ],
      '/skills/': [
        { text: '全部技能', link: '/skills/' },
        ...groups.map(group => ({ text: group.title, link: '/skills/' + group.id })),
      ],
    },
    socialLinks: [{ icon: 'github', mode: 'link', content: repo }],
  },
});
