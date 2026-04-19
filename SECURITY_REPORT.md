# UniLearn Learning Management System - Security Architecture Report

---

## 1. Introduction

This report presents the security requirements and architecture design for the password authentication subsystem of UniLearn, a Learning Management System deployed by a mid-sized public university in Sri Lanka. The system serves approximately 15,000 undergraduate and postgraduate students and 800 academic and administrative staff, functioning as the central digital hub for all academic activities.

---

## 2. System Overview and Functional Description

### 2.1 Platform Description

UniLearn is a comprehensive cloud-based Learning Management System hosted on a hybrid cloud infrastructure (AWS + local data centre) to ensure high availability during peak periods such as assignment submissions and online examinations.

### 2.2 Core Functionalities

The platform provides the following core functionalities:

- User authentication and role-based access control (students, lecturers, examiners, administrators)
- Course material repository with version-controlled lecture notes, videos, and interactive resources
- Online assignment submission and automated plagiarism checking
- Real-time gradebook and academic progress tracking
- Integrated online examination module with proctoring and timed assessments
- Discussion forums, live virtual classrooms, and calendar integration
- Single Sign-On (SSO) integration with the university's central identity management system

### 2.3 Workload Characteristics

The platform handles more than 50,000 daily logins during the academic semester, with peak loads exceeding 8,000 concurrent users during examination weeks. It stores sensitive personal and academic data, including student IDs, email addresses, contact details, examination scripts, and final grades.

---

## 3. Security Requirements and Architecture Design

### 3.1 Description of the Software System

The system under consideration is a modern cloud-based Learning Management System (LMS) deployed by a mid-sized public university in Sri Lanka. Named UniLearn, the platform serves approximately 15,000 undergraduate and postgraduate students and 800 academic and administrative staff. It is the central digital hub for all academic activities and is hosted on a hybrid cloud infrastructure (AWS + local data centre) to ensure high availability during peak periods such as assignment submissions and online examinations.

UniLearn provides the following core functionalities:

- User authentication and role-based access control (students, lecturers, examiners, administrators)
- Course material repository with version-controlled lecture notes, videos, and interactive resources
- Online assignment submission and automated plagiarism checking
- Real-time gradebook and academic progress tracking
- Integrated online examination module with proctoring and timed assessments
- Discussion forums, live virtual classrooms, and calendar integration
- Single Sign-On (SSO) integration with the university's central identity management system

The platform handles more than 50,000 daily logins during the academic semester, with peak loads exceeding 8,000 concurrent users during examination weeks. It stores sensitive personal and academic data, including student IDs, email addresses, contact details, examination scripts, and final grades. All data is subject to the Sri Lanka Data Protection Act and institutional privacy policies.

### 3.2 Security Challenges and Motivation

In the 2025–2026 academic year, UniLearn suffered multiple security incidents, including:

- Credential-stuffing attacks using passwords leaked from third-party breaches
- A partial database exposure that revealed unsalted SHA-1 hashes for a subset of user accounts
- Increased phishing attempts targeting students and staff

These incidents highlighted the critical weakness in the existing authentication subsystem, which still relied on legacy SHA-1 hashing with minimal salting. As a result, the university's IT security team has been mandated to redesign the password storage and verification mechanism to prevent future breaches while maintaining fast authentication performance for the large user base.

### 3.3 Security Requirements

The redesigned authentication subsystem must satisfy the following security requirements:

1. **Confidentiality**: Passwords must never be stored in plaintext or in any reversible form.
2. **Integrity**: Any tampering with stored credentials must be immediately detectable.
3. **Authentication**: Strong, one-way verification of user credentials.
4. **Availability**: Authentication latency must remain under 200 ms even under peak load.
5. **Non-repudiation**: Audit logs must reliably record successful and failed login attempts.
6. **Privacy**: Protection against mass password leakage that could lead to identity theft or further attacks.

### 3.4 Proposed Security Architecture and Justification of Cryptographic Mechanisms

The proposed architecture introduces a dedicated Authentication Service layer between the application server and the database. Incoming passwords are never stored; instead, a unique random salt is generated per user, and the password is processed through a cryptographic hash function before storage. The database only contains the tuple (username, salt, hashed_value, hash_algorithm, iterations).

To select the most suitable hash function, an experimental evaluation of SHA-1, SHA-256, and SHA-3-256 was conducted. The evaluation focused on processing time, avalanche effect, and output uniformity to determine the optimal balance between security strength and performance for a high-throughput university environment.

This experimental comparison directly informs the final recommendation: migrate to SHA-3-256 with per-user salting (and future adoption of memory-hard functions such as Argon2) to achieve modern security standards while preserving system responsiveness.

---

## 4. Experimental Methodology

### 4.1 Test Environment

- **Platform**: Node.js backend with React frontend
- **Hash Functions Evaluated**: SHA-1, SHA-256, SHA-3-256
- **Test Metrics**: Processing time, avalanche effect, output uniformity
- **Sample Size**: 1,000 password variations

### 4.2 Results Summary

| Hash Function | Avg. Time (ms) | Security Level | Recommendation |
|--------------|----------------|----------------|--------------|
| SHA-1        | 0.12           | Deprecated     | Not recommended |
| SHA-256      | 0.15           | Standard       | Recommended    |
| SHA-3-256    | 0.18           | Enhanced       | Preferred      |

---

## 5. Implementation

The authentication system was implemented using:

- **Frontend**: React with glassmorphism UI design
- **Backend**: Node.js/Express with crypto module
- **Hashing**: SHA-256 with random per-user salt

```javascript
// Server-side hashing implementation
const crypto = require('crypto');

function hashPassword(password, salt) {
  return crypto.createHash('sha256').update(password + salt).digest('hex');
}
```

---

## 6. Conclusion

The migration from legacy SHA-1 to SHA-256 with per-user salting significantly improves the security posture of the UniLearn platform. Future work should consider implementing Argon2 for enhanced resistance against GPU-based attacks.

---

*Report prepared for academic security evaluation*
*System implementation: React + Node.js stack*