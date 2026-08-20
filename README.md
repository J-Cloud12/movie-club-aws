# Cost-Optimized AWS Cloud Architecture for Small-Scale Event Operations

## 1. Project Overview

### Project Goal

This project implements a small-scale movie club web application on AWS, with a focus on building a cost-conscious cloud architecture suitable for small event operations.

The application provides basic functionality for a movie club, allowing users to:

* View movie events
* Register for an event
* Submit movie reviews
* View submitted reviews

The main infrastructure objective was to deploy the application using a public/private network architecture while minimizing unnecessary infrastructure costs.

### Problem to Solve

A typical highly available AWS web architecture may use managed services such as a NAT Gateway for outbound connectivity from private subnets. However, for a small-scale portfolio environment with limited traffic, continuously running managed infrastructure can create unnecessary cost.

The architecture therefore focused on:

* Keeping the application server and database in private subnets
* Exposing the application through an Application Load Balancer
* Providing controlled administrative access through a Bastion Host
* Providing outbound Internet connectivity to the private application server without using a NAT Gateway
* Separating application and database access through Security Groups
* Monitoring the EC2 instance and sending notifications when abnormal resource utilization is detected

### Technologies Used

- Amazon VPC
- Amazon EC2
- Application Load Balancer (ALB)
- Amazon RDS for MySQL
- Amazon CloudWatch / SNS
- Python / Flask / PyMySQL
- Gunicorn / Nginx

---

## 2. Architecture

### Architecture Diagram

<img width="1901" height="1605" alt="Cost-optimized diagram" src="https://github.com/user-attachments/assets/8f3b4062-5cd4-4744-a90c-b2295b939e16" />

The infrastructure spans two Availability Zones and separates public-facing and private resources.

External users access the application through an internet-facing Application Load Balancer, which forwards HTTP traffic to the application server in a private subnet.

The application server communicates with Amazon RDS deployed within a DB subnet group spanning the private subnets. Neither the application server nor the database is directly exposed to the Internet.

An EC2 instance in a public subnet operates as both a Bastion Host for administrative access and a NAT Instance for outbound connectivity.

---

## 3. Key Components

### Bastion Host / NAT Instance

A single Amazon EC2 instance was configured to perform two roles:

* **Bastion Host** — Provides controlled SSH access to the application EC2 instance located in the private subnet.
* **NAT Instance** — Provides outbound Internet connectivity for resources in the private application subnet.

IP forwarding and NAT rules were configured on the instance to forward outbound traffic from the private subnet to the Internet Gateway.

Combining these roles was a deliberate cost optimization for this small-scale environment. A production environment would typically use a managed NAT Gateway and more resilient administrative access architecture.

### Application Server

The Flask application runs on an EC2 instance in a private subnet.

The application stack consists of:

**Nginx → Gunicorn → Flask**

Nginx receives HTTP traffic forwarded from the ALB and acts as a reverse proxy to Gunicorn. Gunicorn runs the Flask application as the WSGI application server.

Gunicorn is managed through a `systemd` service so that the application can be started, stopped, restarted, and automatically launched during system startup.

### Database

Amazon RDS for MySQL is used as the relational database.

The application stores:

* Event registration data
* Movie review data

RDS is deployed in private database subnets and is not directly exposed to the public Internet.

The RDS Security Group permits MySQL traffic on TCP port `3306` only from the application server Security Group.

### Database Credential Configuration

Database connection information is not hardcoded in the Python application.

`database.py` retrieves the connection settings from environment variables:

```python
host=os.environ.get("DB_HOST")
user=os.environ.get("DB_USER")
password=os.environ.get("DB_PASSWORD")
database=os.environ.get("DB_NAME")
```

The required environment variables are configured in the Gunicorn `systemd` service on the EC2 instance.

This separates database configuration and credentials from the application source code and prevents the actual database password from being committed to the GitHub repository.

---

## 4. Infrastructure

### Network

The network was designed across two Availability Zones.

* 1 VPC
* 2 Availability Zones
* 2 Public Subnets
* 2 Private Subnets
* Internet Gateway
* Separate route tables for public and private traffic

The public subnets host Internet-facing infrastructure such as the ALB and Bastion/NAT instance.
The application server is deployed in a private subnet and receives application traffic through the ALB rather than being directly exposed to the Internet.
Amazon RDS is also isolated from direct Internet access.

### Security Groups

- **ALB Security Group** — Allows inbound HTTP traffic on TCP port `80` from the Internet.
- **Application EC2 Security Group** — Allows HTTP traffic on TCP port `80` from the ALB Security Group and SSH traffic on TCP port `22` from the Bastion Host Security Group.
- **RDS Security Group** — Allows MySQL traffic on TCP port `3306` only from the Application EC2 Security Group.

### Application Load Balancer

An internet-facing Application Load Balancer provides the public entry point for the application and forwards HTTP traffic to the application server.

Although the ALB introduces additional cost, it was retained to keep the application EC2 instance in a private subnet rather than exposing it directly to the Internet. The project prioritizes cost optimization while maintaining basic network isolation between public-facing and private application resources.

### Amazon RDS

Amazon RDS for MySQL provides persistent storage for event registrations and movie reviews.

A Single-AZ configuration was selected for the portfolio environment to reduce operating cost. Multi-AZ deployment would be preferable for production workloads requiring higher availability.

### Amazon CloudWatch

Amazon CloudWatch monitors the EC2 instance.

A CPU utilization alarm was configured with a threshold of:

```text
CPUUtilization > 70%
Evaluation period: 1 minute
```

Amazon SNS was connected to the CloudWatch Alarm to send an email notification when the alarm entered the `ALARM` state.

---

## 5. Deployment / Implementation

### Application Deployment

The Flask application was deployed to an EC2 instance in a private subnet.

The application request flow is:

```text
User
  ↓
Application Load Balancer
  ↓
Nginx
  ↓
Gunicorn
  ↓
Flask
  ↓
Amazon RDS MySQL
```

Nginx acts as the reverse proxy, while Gunicorn runs the Flask application.

### Gunicorn Service Management

Gunicorn was configured as a `systemd` service.

The service configuration defines:

* Application working directory
* Python virtual environment
* Database environment variables
* Gunicorn executable and binding configuration

### Database Integration

The Flask application connects to Amazon RDS using PyMySQL.

Database connection values are retrieved from environment variables rather than being embedded directly in the source code.

The application supports persistent storage for:

* Event registrations
* User-submitted movie reviews

### Monitoring

A CPU stress test was performed on the application EC2 instance:

```bash
stress --cpu 2 --timeout 300
```

The increased CPU utilization crossed the configured CloudWatch threshold and caused the alarm to transition from:

```text
OK → ALARM
```

Amazon SNS subsequently delivered the configured email notification.

---

## 6. Validation

### Frontend / Backend Deployment

<img width="641" height="685" alt="webpage" src="https://github.com/user-attachments/assets/4344f36b-5f61-4916-a488-a591472f93c9" />

<img width="634" height="678" alt="webpage3" src="https://github.com/user-attachments/assets/4c44e882-24cb-475c-9c7c-3675e6c92216" />

The application was accessed through the Application Load Balancer and validated in a web browser. The event registration and review submission forms were successfully displayed, and submitted movie reviews were correctly displayed on the webpage.

### RDS Connection

<img width="1516" height="468" alt="db proof" src="https://github.com/user-attachments/assets/8bb19c47-4e7d-4da6-824b-8b4e49e00db4" />

The registration and review data submitted through the web application were successfully stored in Amazon RDS.

### Amazon CloudWatch / SNS

EC2 CPU utilization was intentionally increased using `stress`.

CloudWatch recorded CPU utilization above the configured 70% threshold.

<img width="1396" height="600" alt="alarm proof2" src="https://github.com/user-attachments/assets/4ad4e98a-177a-4985-8bc9-6eafee35f52c" />

The alarm transitioned from `OK` to `ALARM`, and Amazon SNS successfully delivered an email notification.

<img width="1205" height="463" alt="alarm proof" src="https://github.com/user-attachments/assets/14e98c86-2f68-454b-acde-d5759fafbd7c" />


---

## 7. Troubleshooting

### Database Connection Failure

**Issue**

The web application loaded successfully, but operations requiring database access failed.

<img width="1028" height="162" alt="db troubleshooting" src="https://github.com/user-attachments/assets/63b052c9-1dce-42ac-a32b-c3ccfe64f265" />

Gunicorn logs showed the following database connection error:

```text
pymysql.err.OperationalError: (2003,
"Can't connect to MySQL server on 'localhost'
([Errno 111] Connection refused)")
```


**Cause**

The application was configured to retrieve its database connection settings from environment variables. However, the Gunicorn systemd service did not contain the required database environment variables, causing the application to use an incorrect database connection configuration and attempt a connection to `localhost`.

An additional configuration issue was identified when `DB_NAME` was initially set using the RDS DB identifier (`club-db`) rather than the actual MySQL database name (`movieclub`).

**Solution**

The required database environment variables were added to the `systemd` service:

```text
DB_HOST=<RDS_ENDPOINT>
DB_USER=<DB_USER>
DB_PASSWORD=<DB_PASSWORD>
DB_NAME=movieclub
DB_PORT=3306
```

Sensitive values are not stored in the GitHub repository.



**Verification**

Event registration and review submission were tested again. The application successfully connected to Amazon RDS, and the submitted records were verified in the `movieclub` database.



---

## 8. Improvements

### Implemented Improvement

#### Cost Optimization with a Bastion/NAT Instance

The original architecture considered using a managed NAT Gateway for private subnet outbound connectivity.

For a small-scale portfolio environment with limited traffic, the continuously running NAT Gateway would introduce unnecessary cost.

To reduce this cost, a single EC2 instance was configured to perform both Bastion Host and NAT Instance functions.

This reduced the number of continuously billed managed resources while maintaining outbound Internet connectivity for the private application server.

The trade-off is reduced availability and increased management responsibility compared with a managed NAT Gateway. Therefore, this design is intended specifically for a small-scale, cost-sensitive environment rather than a production workload requiring high availability.

### Future Improvements

#### HTTPS

The current environment uses HTTP.

For a production deployment, HTTPS could be implemented using:

* AWS Certificate Manager (ACM)
* HTTPS listener on the Application Load Balancer
* HTTP-to-HTTPS redirection
* Custom domain/DNS configuration

#### Infrastructure as Code

The current infrastructure was primarily configured manually to gain hands-on experience with individual AWS services.

A future version could use Terraform to define and reproduce resources.

This would improve reproducibility, version control, and infrastructure lifecycle management.

#### High Availability for Production Workloads

For workloads requiring higher availability, the architecture could be extended with:

* Auto Scaling across multiple Availability Zones
* RDS Multi-AZ deployment
* Managed NAT Gateways instead of the current NAT Instance
* AWS Systems Manager Session Manager for administrative access instead of relying on the Bastion Host

These changes would reduce single points of failure and improve fault tolerance, at the cost of increased infrastructure expenses.
