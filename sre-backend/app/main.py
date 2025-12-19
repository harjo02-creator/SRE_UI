from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from enum import Enum
import uuid

app = FastAPI(title="Agentic SRE Platform API")

# Disable CORS. Do not remove this for full-stack development.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods
    allow_headers=["*"],  # Allows all headers
)

# Enums
class PersonaType(str, Enum):
    MAINFRAME_SRE = "mainframe_sre"
    CLOUD_SRE = "cloud_sre"
    NETWORK_SRE = "network_sre"

class IncidentSeverity(str, Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"

class IncidentStatus(str, Enum):
    OPEN = "open"
    INVESTIGATING = "investigating"
    RESOLVED = "resolved"

class ApprovalStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"

class ChangeType(str, Enum):
    DEPLOYMENT = "deployment"
    CONFIG_CHANGE = "config_change"
    SCALING = "scaling"
    MAINTENANCE = "maintenance"

# Pydantic Models
class Persona(BaseModel):
    id: str
    name: str
    type: PersonaType
    description: str
    default_prompts: list[str]
    entitlements: list[str]
    dashboard_widgets: list[str]

class ChatMessage(BaseModel):
    id: str
    persona_id: str
    role: str
    content: str
    timestamp: datetime

class ChatRequest(BaseModel):
    persona_id: str
    message: str

class Incident(BaseModel):
    id: str
    title: str
    description: str
    severity: IncidentSeverity
    status: IncidentStatus
    affected_systems: list[str]
    ai_summary: str
    ai_recommendations: list[str]
    created_at: datetime
    updated_at: datetime
    persona_types: list[PersonaType]

class EnvironmentChange(BaseModel):
    id: str
    title: str
    change_type: ChangeType
    description: str
    affected_systems: list[str]
    ai_impact_analysis: str
    risk_level: str
    timestamp: datetime
    persona_types: list[PersonaType]

class ApprovalRequest(BaseModel):
    id: str
    title: str
    description: str
    action_type: str
    proposed_action: str
    risk_assessment: str
    ai_recommendation: str
    status: ApprovalStatus
    requested_by: str
    created_at: datetime
    persona_types: list[PersonaType]

class ApprovalAction(BaseModel):
    action: str
    comment: Optional[str] = None

class DashboardMetric(BaseModel):
    id: str
    name: str
    value: str
    trend: str
    status: str
    persona_types: list[PersonaType]

# In-memory database
personas_db: dict[str, Persona] = {}
chat_history_db: dict[str, list[ChatMessage]] = {}
incidents_db: dict[str, Incident] = {}
changes_db: dict[str, EnvironmentChange] = {}
approvals_db: dict[str, ApprovalRequest] = {}
metrics_db: dict[str, DashboardMetric] = {}

def init_sample_data():
    personas_db["mainframe_sre"] = Persona(
        id="mainframe_sre",
        name="Mainframe SRE",
        type=PersonaType.MAINFRAME_SRE,
        description="Site Reliability Engineer focused on mainframe systems, batch jobs, and legacy infrastructure",
        default_prompts=[
            "Show me the status of all batch jobs",
            "What mainframe incidents are currently open?",
            "Analyze CICS region performance",
            "Check DB2 subsystem health",
            "Review JES2 spool utilization"
        ],
        entitlements=["view_batch_jobs", "view_cics", "view_db2", "restart_jobs", "view_incidents"],
        dashboard_widgets=["batch_job_status", "cics_regions", "db2_health", "mq_queues", "incident_summary"]
    )
    
    personas_db["cloud_sre"] = Persona(
        id="cloud_sre",
        name="Cloud SRE",
        type=PersonaType.CLOUD_SRE,
        description="Site Reliability Engineer focused on cloud infrastructure, Kubernetes, and modern applications",
        default_prompts=[
            "Show me Kubernetes cluster health",
            "What are the current cloud incidents?",
            "Analyze pod resource utilization",
            "Check service mesh status",
            "Review recent deployments"
        ],
        entitlements=["view_k8s", "view_cloud_metrics", "scale_pods", "restart_services", "view_incidents"],
        dashboard_widgets=["k8s_cluster_health", "pod_status", "service_mesh", "cloud_costs", "incident_summary"]
    )
    
    personas_db["network_sre"] = Persona(
        id="network_sre",
        name="Network SRE",
        type=PersonaType.NETWORK_SRE,
        description="Site Reliability Engineer focused on network infrastructure, connectivity, and security",
        default_prompts=[
            "Show me network latency metrics",
            "What network incidents are open?",
            "Analyze firewall rule changes",
            "Check load balancer health",
            "Review DNS resolution times"
        ],
        entitlements=["view_network", "view_firewall", "view_dns", "modify_routes", "view_incidents"],
        dashboard_widgets=["network_latency", "firewall_status", "load_balancers", "dns_health", "incident_summary"]
    )
    
    incidents_db["inc-001"] = Incident(
        id="inc-001",
        title="High CPU utilization on PROD CICS region",
        description="CICS region CICSPRD1 showing sustained CPU usage above 85% for the past 30 minutes",
        severity=IncidentSeverity.HIGH,
        status=IncidentStatus.INVESTIGATING,
        affected_systems=["CICSPRD1", "LPAR-PROD-01"],
        ai_summary="The CICS region is experiencing high CPU due to an unusually large number of concurrent transactions. Analysis suggests a possible runaway task or inefficient program loop.",
        ai_recommendations=[
            "Review active tasks using CEMT I TASK",
            "Check for long-running transactions",
            "Consider enabling auxiliary trace for detailed analysis",
            "Prepare to restart region if CPU doesn't stabilize"
        ],
        created_at=datetime.now(),
        updated_at=datetime.now(),
        persona_types=[PersonaType.MAINFRAME_SRE]
    )
    
    incidents_db["inc-002"] = Incident(
        id="inc-002",
        title="Kubernetes pod crashlooping in production",
        description="Payment service pods are crashlooping with OOMKilled status",
        severity=IncidentSeverity.CRITICAL,
        status=IncidentStatus.OPEN,
        affected_systems=["payment-service", "k8s-prod-cluster"],
        ai_summary="Memory leak detected in payment-service v2.3.1. The service is consuming memory at an abnormal rate, likely due to unclosed database connections in the new release.",
        ai_recommendations=[
            "Rollback to payment-service v2.3.0",
            "Increase memory limits temporarily as a stopgap",
            "Review recent code changes for connection pooling",
            "Enable heap dump on OOM for analysis"
        ],
        created_at=datetime.now(),
        updated_at=datetime.now(),
        persona_types=[PersonaType.CLOUD_SRE]
    )
    
    incidents_db["inc-003"] = Incident(
        id="inc-003",
        title="Network latency spike to US-EAST region",
        description="Latency to US-EAST-1 increased from 20ms to 150ms",
        severity=IncidentSeverity.MEDIUM,
        status=IncidentStatus.INVESTIGATING,
        affected_systems=["us-east-1-gateway", "core-router-01"],
        ai_summary="BGP route changes detected from upstream provider. Traffic is being routed through a suboptimal path. This correlates with maintenance announced by the ISP.",
        ai_recommendations=[
            "Monitor ISP status page for updates",
            "Consider failing over to backup provider",
            "Alert affected service owners",
            "Document for post-incident review"
        ],
        created_at=datetime.now(),
        updated_at=datetime.now(),
        persona_types=[PersonaType.NETWORK_SRE, PersonaType.CLOUD_SRE]
    )
    
    changes_db["chg-001"] = EnvironmentChange(
        id="chg-001",
        title="DB2 subsystem maintenance window",
        change_type=ChangeType.MAINTENANCE,
        description="Scheduled DB2 maintenance for index reorganization",
        affected_systems=["DB2PROD", "BATCH-JOBS"],
        ai_impact_analysis="This maintenance will temporarily increase I/O latency. Batch jobs scheduled during this window may experience 15-20% longer run times. Online transactions should see minimal impact.",
        risk_level="medium",
        timestamp=datetime.now(),
        persona_types=[PersonaType.MAINFRAME_SRE]
    )
    
    changes_db["chg-002"] = EnvironmentChange(
        id="chg-002",
        title="Kubernetes cluster upgrade to 1.28",
        change_type=ChangeType.DEPLOYMENT,
        description="Rolling upgrade of production Kubernetes cluster",
        affected_systems=["k8s-prod-cluster", "all-services"],
        ai_impact_analysis="Rolling upgrade will cause brief pod rescheduling. Services with proper pod disruption budgets will maintain availability. Estimated completion time: 2 hours.",
        risk_level="high",
        timestamp=datetime.now(),
        persona_types=[PersonaType.CLOUD_SRE]
    )
    
    approvals_db["apr-001"] = ApprovalRequest(
        id="apr-001",
        title="Scale payment-service to 10 replicas",
        description="Increase payment-service replicas from 5 to 10 to handle increased load",
        action_type="scaling",
        proposed_action="kubectl scale deployment payment-service --replicas=10",
        risk_assessment="Low risk - horizontal scaling with existing resource quotas",
        ai_recommendation="APPROVE - Current load metrics show 85% capacity utilization. Scaling to 10 replicas will provide adequate headroom for projected traffic increase.",
        status=ApprovalStatus.PENDING,
        requested_by="agentic-sre-bot",
        created_at=datetime.now(),
        persona_types=[PersonaType.CLOUD_SRE]
    )
    
    approvals_db["apr-002"] = ApprovalRequest(
        id="apr-002",
        title="Restart CICS region CICSPRD1",
        description="Emergency restart of CICS region to resolve high CPU issue",
        action_type="restart",
        proposed_action="CEMT PERFORM SHUTDOWN IMMEDIATE followed by region restart",
        risk_assessment="Medium risk - will cause brief service interruption for mainframe transactions",
        ai_recommendation="APPROVE WITH CAUTION - Recommend coordinating with business stakeholders. Estimated downtime: 3-5 minutes. Consider draining active tasks first.",
        status=ApprovalStatus.PENDING,
        requested_by="agentic-sre-bot",
        created_at=datetime.now(),
        persona_types=[PersonaType.MAINFRAME_SRE]
    )
    
    approvals_db["apr-003"] = ApprovalRequest(
        id="apr-003",
        title="Update firewall rules for new API gateway",
        description="Add ingress rules to allow traffic to new API gateway on port 8443",
        action_type="config_change",
        proposed_action="Add firewall rule: ALLOW TCP 8443 FROM 10.0.0.0/8 TO api-gateway-prod",
        risk_assessment="Low risk - additive change, no existing rules modified",
        ai_recommendation="APPROVE - Rule follows security best practices. Source IP range is appropriately scoped to internal network.",
        status=ApprovalStatus.PENDING,
        requested_by="agentic-sre-bot",
        created_at=datetime.now(),
        persona_types=[PersonaType.NETWORK_SRE]
    )
    
    metrics_db["met-001"] = DashboardMetric(
        id="met-001",
        name="Batch Job Success Rate",
        value="98.5%",
        trend="up",
        status="healthy",
        persona_types=[PersonaType.MAINFRAME_SRE]
    )
    
    metrics_db["met-002"] = DashboardMetric(
        id="met-002",
        name="CICS Transaction Rate",
        value="1,250 TPS",
        trend="stable",
        status="healthy",
        persona_types=[PersonaType.MAINFRAME_SRE]
    )
    
    metrics_db["met-003"] = DashboardMetric(
        id="met-003",
        name="Pod Availability",
        value="99.2%",
        trend="down",
        status="warning",
        persona_types=[PersonaType.CLOUD_SRE]
    )
    
    metrics_db["met-004"] = DashboardMetric(
        id="met-004",
        name="Cluster CPU Utilization",
        value="72%",
        trend="up",
        status="warning",
        persona_types=[PersonaType.CLOUD_SRE]
    )
    
    metrics_db["met-005"] = DashboardMetric(
        id="met-005",
        name="Network Latency (avg)",
        value="45ms",
        trend="up",
        status="warning",
        persona_types=[PersonaType.NETWORK_SRE]
    )
    
    metrics_db["met-006"] = DashboardMetric(
        id="met-006",
        name="Firewall Rules Active",
        value="1,247",
        trend="stable",
        status="healthy",
        persona_types=[PersonaType.NETWORK_SRE]
    )

init_sample_data()

@app.get("/healthz")
async def healthz():
    return {"status": "ok"}

@app.get("/api/personas")
async def get_personas():
    return list(personas_db.values())

@app.get("/api/personas/{persona_id}")
async def get_persona(persona_id: str):
    if persona_id not in personas_db:
        raise HTTPException(status_code=404, detail="Persona not found")
    return personas_db[persona_id]

@app.post("/api/chat")
async def send_chat_message(request: ChatRequest):
    persona = personas_db.get(request.persona_id)
    if not persona:
        raise HTTPException(status_code=404, detail="Persona not found")
    
    user_msg_id = str(uuid.uuid4())
    user_message = ChatMessage(
        id=user_msg_id,
        persona_id=request.persona_id,
        role="user",
        content=request.message,
        timestamp=datetime.now()
    )
    
    if request.persona_id not in chat_history_db:
        chat_history_db[request.persona_id] = []
    
    chat_history_db[request.persona_id].append(user_message)
    
    ai_response = generate_ai_response(persona, request.message)
    
    assistant_msg_id = str(uuid.uuid4())
    assistant_message = ChatMessage(
        id=assistant_msg_id,
        persona_id=request.persona_id,
        role="assistant",
        content=ai_response,
        timestamp=datetime.now()
    )
    
    chat_history_db[request.persona_id].append(assistant_message)
    
    return assistant_message

@app.get("/api/chat/{persona_id}/history")
async def get_chat_history(persona_id: str):
    if persona_id not in personas_db:
        raise HTTPException(status_code=404, detail="Persona not found")
    return chat_history_db.get(persona_id, [])

@app.delete("/api/chat/{persona_id}/history")
async def clear_chat_history(persona_id: str):
    if persona_id not in personas_db:
        raise HTTPException(status_code=404, detail="Persona not found")
    chat_history_db[persona_id] = []
    return {"status": "cleared"}

@app.get("/api/incidents")
async def get_incidents(persona_id: Optional[str] = None):
    incidents = list(incidents_db.values())
    if persona_id and persona_id in personas_db:
        persona = personas_db[persona_id]
        incidents = [i for i in incidents if persona.type in i.persona_types]
    return incidents

@app.get("/api/incidents/{incident_id}")
async def get_incident(incident_id: str):
    if incident_id not in incidents_db:
        raise HTTPException(status_code=404, detail="Incident not found")
    return incidents_db[incident_id]

@app.get("/api/changes")
async def get_changes(persona_id: Optional[str] = None):
    changes = list(changes_db.values())
    if persona_id and persona_id in personas_db:
        persona = personas_db[persona_id]
        changes = [c for c in changes if persona.type in c.persona_types]
    return changes

@app.get("/api/changes/{change_id}")
async def get_change(change_id: str):
    if change_id not in changes_db:
        raise HTTPException(status_code=404, detail="Change not found")
    return changes_db[change_id]

@app.get("/api/approvals")
async def get_approvals(persona_id: Optional[str] = None, status: Optional[ApprovalStatus] = None):
    approvals = list(approvals_db.values())
    if persona_id and persona_id in personas_db:
        persona = personas_db[persona_id]
        approvals = [a for a in approvals if persona.type in a.persona_types]
    if status:
        approvals = [a for a in approvals if a.status == status]
    return approvals

@app.get("/api/approvals/{approval_id}")
async def get_approval(approval_id: str):
    if approval_id not in approvals_db:
        raise HTTPException(status_code=404, detail="Approval request not found")
    return approvals_db[approval_id]

@app.post("/api/approvals/{approval_id}/action")
async def process_approval(approval_id: str, action: ApprovalAction):
    if approval_id not in approvals_db:
        raise HTTPException(status_code=404, detail="Approval request not found")
    
    approval = approvals_db[approval_id]
    if approval.status != ApprovalStatus.PENDING:
        raise HTTPException(status_code=400, detail="Approval already processed")
    
    if action.action == "approve":
        approval.status = ApprovalStatus.APPROVED
    elif action.action == "reject":
        approval.status = ApprovalStatus.REJECTED
    else:
        raise HTTPException(status_code=400, detail="Invalid action")
    
    approvals_db[approval_id] = approval
    return approval

@app.get("/api/metrics")
async def get_metrics(persona_id: Optional[str] = None):
    metrics = list(metrics_db.values())
    if persona_id and persona_id in personas_db:
        persona = personas_db[persona_id]
        metrics = [m for m in metrics if persona.type in m.persona_types]
    return metrics

def generate_ai_response(persona: Persona, message: str) -> str:
    message_lower = message.lower()
    
    if persona.type == PersonaType.MAINFRAME_SRE:
        if "batch" in message_lower or "job" in message_lower:
            return """Based on my analysis of the current batch job status:

**Active Jobs:** 47 jobs currently running
**Queued Jobs:** 23 jobs waiting in JES2 queue
**Failed Jobs (last 24h):** 3 jobs

The failed jobs are:
1. PAYROLL01 - JCL error on step SORT01 (abend S0C7)
2. GLPOST02 - Dataset not found (IEF212I)
3. RPTGEN05 - Time exceeded (S322)

**Recommendation:** The S0C7 abend in PAYROLL01 suggests a data exception. I recommend reviewing the input file for invalid numeric data. Would you like me to prepare a restart procedure?"""
        
        elif "cics" in message_lower:
            return """CICS Region Status Summary:

| Region | Status | CPU% | Storage% | Active Tasks |
|--------|--------|------|----------|--------------|
| CICSPRD1 | WARNING | 87% | 62% | 145 |
| CICSPRD2 | HEALTHY | 45% | 58% | 98 |
| CICSDEV1 | HEALTHY | 12% | 34% | 23 |

**Alert:** CICSPRD1 is showing elevated CPU usage. Analysis indicates a potential runaway task in transaction PAYM. 

**AI Recommendation:** Consider using CEMT SET TASK PURGE for the long-running task if it exceeds the threshold. I can prepare the command for your approval."""
        
        elif "db2" in message_lower:
            return """DB2 Subsystem Health Report:

**DB2PROD Status:** ACTIVE
- Buffer Pool Hit Ratio: 98.7% (Healthy)
- Log Write Rate: 1,247 writes/sec
- Active Threads: 89/150
- Lock Escalations (last hour): 2

**Potential Issue Detected:** Table CUSTOMER.TRANSACTIONS showing increased lock contention. This correlates with the batch job TXNLOAD currently running.

**Recommendation:** Consider scheduling TXNLOAD during off-peak hours or implementing row-level locking for the affected table."""
        
        else:
            return f"""As your Mainframe SRE assistant, I can help you with:

- **Batch Job Management:** Monitor, restart, and analyze batch job failures
- **CICS Operations:** View region status, manage transactions, analyze performance
- **DB2 Administration:** Check subsystem health, analyze query performance
- **MQ Series:** Monitor queue depths and channel status
- **Incident Response:** Get AI-powered analysis of mainframe incidents

What would you like me to help you with? You can also try one of the suggested prompts."""
    
    elif persona.type == PersonaType.CLOUD_SRE:
        if "kubernetes" in message_lower or "k8s" in message_lower or "cluster" in message_lower:
            return """Kubernetes Cluster Health Overview:

**Cluster:** k8s-prod-cluster
- **Nodes:** 12/12 Ready
- **Pods:** 847 Running, 3 Pending, 2 CrashLoopBackOff
- **CPU Utilization:** 72% (Warning threshold: 80%)
- **Memory Utilization:** 68%

**Issues Detected:**
1. `payment-service` - 2 pods in CrashLoopBackOff (OOMKilled)
2. `inventory-api` - 3 pods pending due to resource constraints

**AI Analysis:** The payment-service memory leak appears to be related to the v2.3.1 release. Database connection pooling changes in this version may not be releasing connections properly.

**Recommended Actions:**
1. Rollback payment-service to v2.3.0
2. Scale inventory-api node pool to accommodate pending pods

Would you like me to prepare these actions for approval?"""
        
        elif "deployment" in message_lower or "deploy" in message_lower:
            return """Recent Deployments (Last 24 Hours):

| Service | Version | Status | Time | Deployed By |
|---------|---------|--------|------|-------------|
| payment-service | v2.3.1 | DEGRADED | 6h ago | CI/CD |
| user-api | v1.8.0 | HEALTHY | 12h ago | CI/CD |
| notification-svc | v3.2.1 | HEALTHY | 18h ago | manual |

**Deployment Risk Analysis:**
- payment-service v2.3.1 is showing signs of memory issues
- Rollback to v2.3.0 is recommended
- All other deployments are performing within expected parameters

Would you like me to initiate a rollback for payment-service?"""
        
        elif "pod" in message_lower or "resource" in message_lower:
            return """Pod Resource Utilization Analysis:

**Top Resource Consumers:**
1. `elasticsearch-data-0` - CPU: 89%, Memory: 12Gi/16Gi
2. `kafka-broker-1` - CPU: 76%, Memory: 8Gi/12Gi
3. `payment-service-7d8f9` - CPU: 45%, Memory: 3.8Gi/4Gi (OOM Risk)

**Resource Optimization Recommendations:**
- payment-service: Increase memory limit to 6Gi or fix memory leak
- elasticsearch: Consider adding another data node
- kafka: Current utilization is acceptable

**Cost Impact:** Implementing these changes would increase monthly cloud spend by approximately $450."""
        
        else:
            return f"""As your Cloud SRE assistant, I can help you with:

- **Kubernetes Management:** Cluster health, pod status, deployments
- **Service Mesh:** Istio configuration, traffic management
- **Cloud Resources:** AWS/GCP/Azure resource monitoring
- **Cost Optimization:** Resource utilization and cost analysis
- **Incident Response:** AI-powered analysis of cloud incidents

What would you like me to help you with? You can also try one of the suggested prompts."""
    
    elif persona.type == PersonaType.NETWORK_SRE:
        if "latency" in message_lower:
            return """Network Latency Analysis:

**Current Latency Metrics:**
| Route | Current | Baseline | Status |
|-------|---------|----------|--------|
| US-EAST-1 | 145ms | 20ms | CRITICAL |
| US-WEST-2 | 35ms | 30ms | HEALTHY |
| EU-WEST-1 | 85ms | 80ms | HEALTHY |
| AP-SOUTH-1 | 180ms | 175ms | HEALTHY |

**Root Cause Analysis:**
The US-EAST-1 latency spike correlates with BGP route changes from our upstream provider (AS12345). Traffic is currently being routed through Chicago instead of the direct NYC path.

**ISP Status:** Maintenance in progress (ETA: 2 hours)

**Mitigation Options:**
1. Failover to backup provider (estimated latency: 45ms)
2. Wait for ISP maintenance completion
3. Implement traffic steering to route around affected path"""
        
        elif "firewall" in message_lower:
            return """Firewall Status Report:

**Active Rules:** 1,247
**Recent Changes (24h):** 3 rules added, 1 rule modified

**Security Analysis:**
- No overly permissive rules detected
- All rules have proper documentation
- 23 rules haven't matched traffic in 90+ days (candidates for cleanup)

**Pending Changes:**
1. Add ingress rule for new API gateway (port 8443) - Awaiting approval

**Recommendation:** Consider reviewing and removing the 23 stale rules to reduce attack surface and improve firewall performance."""
        
        elif "dns" in message_lower:
            return """DNS Health Report:

**Resolution Times:**
- Internal DNS: 2.3ms (Healthy)
- External DNS: 15.7ms (Healthy)
- Recursive queries: 45ms avg

**Query Volume:** 125,000 queries/minute

**Issues Detected:** None

**Cache Statistics:**
- Hit Rate: 94.2%
- Cache Size: 78% utilized

All DNS infrastructure is operating within normal parameters."""
        
        else:
            return f"""As your Network SRE assistant, I can help you with:

- **Latency Monitoring:** Track and analyze network latency across regions
- **Firewall Management:** Review rules, analyze security posture
- **Load Balancers:** Health checks, traffic distribution
- **DNS Operations:** Resolution times, cache management
- **Incident Response:** AI-powered analysis of network incidents

What would you like me to help you with? You can also try one of the suggested prompts."""
    
    return "I'm here to help you with SRE tasks. Please select a persona or ask me a specific question about your infrastructure."
