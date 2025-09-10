export default function useMemoryTools() {
  const token = localStorage.getItem('ACCESS_TOKENS') || '';

  async function getMemory() {
    const res = await fetch('/memory/get?user_id=default', {
      headers: { Authorization: 'Bearer ' + token }
    });
    return await res.json();
  }

  async function recallMemory(category = '', limit = 10) {
    const params = new URLSearchParams({
      user_id: 'default',
      category: category,
      limit: limit.toString()
    });
    const res = await fetch('/memory/get?' + params.toString(), {
      headers: { Authorization: 'Bearer ' + token }
    });
    return await res.json();
  }

  async function injectMemory(content) {
    const res = await fetch('/memory/import', {
      method: 'POST',
      headers: {
        Authorization: 'Bearer ' + token,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({ user_id: 'default', memory: content })
    });
    return await res.json();
  }

  return {
    getMemory,
    recallMemory,
    injectMemory
  };
}