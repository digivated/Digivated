const root = document.querySelector('[data-tools-index]');
const dataNode = document.getElementById('tool-index');
if (root && dataNode) {
  const tools = JSON.parse(dataNode.textContent || '[]');
  const search = root.querySelector('[data-tool-search]');
  const results = root.querySelector('[data-tool-results]');
  const status = root.querySelector('[data-tool-status]');
  const paint = () => {
    const query = search.value.trim().toLocaleLowerCase().slice(0, 80);
    results.replaceChildren();
    if (query.length < 2) {
      results.hidden = true;
      status.hidden = true;
      return;
    }
    const found = tools.filter(tool => `${tool.n} ${tool.c} ${tool.h}`.toLocaleLowerCase().includes(query)).slice(0, 40);
    status.hidden = false;
    status.textContent = found.length ? `${found.length} matching tools` : 'Nothing matches that.';
    results.hidden = found.length === 0;
    for (const tool of found) {
      const item = document.createElement('li');
      const link = document.createElement('a');
      link.className = 'rl-card';
      link.href = tool.h;
      link.target = '_blank';
      link.rel = 'noopener noreferrer';
      const text = document.createElement('span');
      text.className = 'rl-text';
      const name = document.createElement('strong');
      name.textContent = tool.n;
      const category = document.createElement('small');
      category.textContent = tool.c;
      text.append(name, category);
      link.append(text);
      item.append(link);
      results.append(item);
    }
  };
  let timer = 0;
  search.addEventListener('input', () => { clearTimeout(timer); timer = setTimeout(paint, 120); });
}
