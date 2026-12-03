const escapeHtml = (value) => String(value).replace(/[&<>"']/g, char => ({
  '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
})[char]);

function httpUrl(value) {
  const url = new URL(value);
  if (!['http:', 'https:'].includes(url.protocol)) throw new Error('Links must use http or https.');
  return escapeHtml(value);
}

function renderProjects(projects) {
  if (!Array.isArray(projects)) throw new Error('projects must be an array.');
  if (!projects.length) return '';
  const cards = projects.map(project => {
    if (!project.title || !project.summary) throw new Error('Each project needs title and summary.');
    const tags = project.tags?.length
      ? `<ul class="project-tags">${project.tags.map(tag => `<li>${escapeHtml(tag)}</li>`).join('')}</ul>` : '';
    const links = [['repoUrl', 'GitHub'], ['demoUrl', 'Demo']]
      .filter(([key]) => project[key])
      .map(([key, label]) => `<a href="${httpUrl(project[key])}" target="_blank" rel="noopener noreferrer">${label} <span aria-hidden="true">↗</span><span class="sr-only"> (새 탭)</span></a>`).join('');
    return `<article class="project-card"><h3>${escapeHtml(project.title)}</h3><p>${escapeHtml(project.summary)}</p>${tags}${links ? `<div class="project-links">${links}</div>` : ''}</article>`;
  }).join('\n');
  return `<section class="projects" id="projects" aria-labelledby="projects-heading"><div class="section-label">04 / Projects</div><div><h2 id="projects-heading">작은 시도와 프로젝트</h2><div class="project-grid">${cards}</div></div></section>`;
}

export function renderSite(content, template) {
  const values = Object.fromEntries(Object.entries(content)
    .filter(([key]) => key !== 'projects')
    .map(([key, value]) => [key, key.endsWith('Url') ? httpUrl(value) : escapeHtml(value)]));
  values.projects = renderProjects(content.projects ?? []);
  return template.replace(/\{\{(\w+)\}\}/g, (_, key) => {
    if (!Object.hasOwn(values, key)) throw new Error(`Missing content field: ${key}`);
    return values[key];
  });
}
