import express from 'express';
import cors from 'cors';
import crypto from 'crypto';

const app = express();
const PORT = 3001;

app.use(cors());
app.use(express.json());

const users = new Map();

function hashPassword(password, salt) {
  return crypto.createHash('sha256').update(password + salt).digest('hex');
}

function createUser(username, password) {
  const salt = crypto.randomBytes(16).toString('hex');
  const hash = hashPassword(password, salt);
  users.set(username, { username, hash, salt });
  return { username, hash, salt };
}

createUser('admin', 'password123');
createUser('demo', 'demo1234');

app.post('/api/register', (req, res) => {
  const { username, password } = req.body;
  
  if (!username || !password) {
    return res.json({ success: false, message: 'Username and password required' });
  }
  
  if (users.has(username)) {
    return res.json({ success: false, message: 'User already exists' });
  }
  
  createUser(username, password);
  res.json({ success: true, message: 'User registered successfully' });
});

app.post('/api/login', (req, res) => {
  const { username, password } = req.body;
  
  if (!username || !password) {
    return res.status(400).json({ success: false, message: 'Username and password required' });
  }
  
  const user = users.get(username);
  
  if (!user) {
    return res.json({ success: false, message: 'Invalid credentials' });
  }
  
  const inputHash = hashPassword(password, user.salt);
  
  if (inputHash === user.hash) {
    return res.json({ success: true, message: 'Login successful', username: user.username });
  }
  
  res.json({ success: false, message: 'Invalid credentials' });
});

app.listen(PORT, () => {
  console.log(`Server running on http://localhost:${PORT}`);
});