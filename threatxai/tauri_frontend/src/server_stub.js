const axios = require('axios');
(async () => {
  try {
    const sample = { 'data': { } }; // fill sample keys if you want
    const res = await axios.post('http://127.0.0.1:8080/predict', sample, {timeout:5000});
    console.log('Response from server:', res.data);
  } catch (e) {
    console.error('Error calling server:', e.message);
  }
})();
