import { withBase } from '@rspress/core/runtime';
import { useState } from 'react';
import { groups } from './skills';

declare const PRAXIS_MANUAL: string[];

const skills = groups.flatMap(group => group.items.map(([name, label, prompt]) => ({
  name,
  label,
  prompt,
  mode: PRAXIS_MANUAL.includes(name) ? '手动触发' : '自动触发',
  group,
})));

export function Library() {
  const [query, setQuery] = useState('');
  const [mode, setMode] = useState('全部');
  const term = query.trim().toLowerCase();
  const results = skills.filter(skill =>
    (mode === '全部' || skill.mode === mode) &&
    [skill.name, skill.label, skill.prompt, skill.group.title].some(value => value.toLowerCase().includes(term)),
  );

  return (
    <div className="library">
      <div className="filters">
        <div>
          {['全部', '自动触发', '手动触发'].map(filter => (
            <button key={filter} aria-pressed={mode === filter} onClick={() => setMode(filter)}>
              {filter} <span>{filter === '全部' ? skills.length : skills.filter(skill => skill.mode === filter).length}</span>
            </button>
          ))}
        </div>
        <input type="search" value={query} onChange={event => setQuery(event.target.value)}
          aria-label="搜索技能" placeholder="搜索技能名或任务" />
      </div>
      {groups.map(group => {
        const matches = results.filter(skill => skill.group === group);
        if (!matches.length) return null;
        return (
          <section key={group.id}>
            <h2>{group.title}</h2>
            {matches.map(skill => (
              <a className="skill" key={skill.name} href={withBase('/skills/' + group.id + '#' + skill.name)}>
                <strong>{skill.name}</strong>
                <span>{skill.label}</span>
                <small>{skill.mode}</small>
              </a>
            ))}
          </section>
        );
      })}
      {!results.length && <p role="status">没找到匹配的技能。{' '}
        <button onClick={() => { setMode('全部'); setQuery(''); }}>查看全部技能</button>
      </p>}
    </div>
  );
}
