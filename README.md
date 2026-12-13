# HOSPITALLY (Hemotrix)

![Hospitally Banner](hospitally-banner.svg)

**An on-demand emergency blood donation platform built with Flask and PostgreSQL, connecting verified volunteer donors with hospitals in critical need.**

**Live Demo:** [https://hospitally-39el.onrender.com/](https://hospitally-39el.onrender.com/)

### App Preview

![Hospitally App Preview](hospitally-preview.svg)

---

## Overview

Hospitally (Hemotrix) streamlines emergency blood requests and donor coordination. Hospitals can submit urgent blood requests by blood group and urgency level, while volunteer donors can register and get matched in real time.

## Key Features

- **Emergency Blood Requests:** Dedicated hospital request workflow (`/request_blood`) supporting all 8 blood groups (`A+`, `A-`, `B+`, `B-`, `O+`, `O-`, `AB+`, `AB-`).
- **Real-Time Donor Registration:** Volunteer donor onboarding and availability tracking.
- **Secure Admin Access:** JWT-protected administrative controls for managing donors and hospital requests.
- **Responsive UI:** Clean, fast interface designed for urgent medical response workflows.

## Tech Stack

- **Backend:** Flask • Python
- **Database:** PostgreSQL
- **Authentication:** JWT (JSON Web Tokens)
- **Deployment:** Render (`https://hospitally-39el.onrender.com/`)
