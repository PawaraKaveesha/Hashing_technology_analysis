# 🔐 Cryptography Login System & Hash Algorithm Evaluation

## 📌 Overview
This project was developed as part of the **Security Architectures & Cryptography** module.  
It focuses on implementing secure authentication mechanisms and experimentally evaluating cryptographic hash algorithms.

The system demonstrates how modern applications protect user credentials using **hashing techniques** and analyses the performance and security characteristics of different algorithms.

---

## 🎯 Objectives
- Implement a secure login system using cryptographic hashing  
- Compare hash algorithms based on:
  - Execution time  
  - Output characteristics  
  - Avalanche effect  
- Understand trade-offs between **security and performance**  
- Design a system aligned with real-world **security requirements**

---

## 🧩 System Scenario
We designed a **web-based authentication system** where users log in using credentials.

### Security Requirements:
- **Confidentiality** → Protect user data  
- **Integrity** → Prevent data tampering  
- **Authentication** → Verify identity  
- **Availability** → Ensure system accessibility  

---

## 🏗️ System Architecture

### Frontend
- React.js  
- Handles user interface and input validation  

### Backend
- Node.js with Express  
- Processes login requests  
- Applies hashing algorithms  

### Database
- Stores **hashed passwords only** (no plain text)

---

## 🔐 Cryptographic Implementation

### Algorithms Used:
- SHA-1  
- SHA-256  
- SHA-3  

### Security Enhancements:
- **Salted hashing** to prevent rainbow table attacks  
- Use of **industry-standard cryptographic libraries**  

---

## ⚙️ Methodology

### Experimental Setup:
- Tested with multiple input sizes (10KB – 500KB)  
- Measured:
  - Execution time  
  - Throughput  
  - Avalanche effect  

### Process:
1. Input data is provided  
2. Hash function is applied  
3. Execution time is recorded  
4. Output is analysed  

---

## 📊 Results & Visualisation

### Key Findings:
- **SHA-1**
  - Fastest but least secure  
- **SHA-256**
  - Best balance of performance and security  
- **SHA-3**
  - Most secure but computationally heavier  

### Observations:
- Execution time increases with input size  
- Stronger algorithms require more computation  
- Avalanche effect confirmed in all algorithms  

---

## 🧠 Technical Analysis
- SHA-1 is **deprecated** and vulnerable  
- SHA-256 is **widely used and practical**  
- SHA-3 offers **future-proof security**  

### Trade-off:
Higher security → Higher computational cost  

---

## ⚠️ Limitations
- Limited dataset size  
- No real-world attack simulations  
- Performance depends on hardware environment  

---

## 🚀 Future Work
- Implement real-time attack simulations  
- Extend system with hybrid encryption (AES + RSA)  
- Deploy in cloud environment for scalability testing  

---

## 🛠️ Technologies Used
- React.js  
- Node.js  
- Express.js  
- Cryptographic libraries (SHA implementations)  

---

## 📂 Project Structure
