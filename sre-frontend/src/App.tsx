import { useState, useEffect, useRef } from 'react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { Input } from '@/components/ui/input'
import { ScrollArea } from '@/components/ui/scroll-area'
import { 
  Server, 
  Cloud, 
  Network, 
  MessageSquare, 
  AlertTriangle, 
  CheckCircle, 
  XCircle, 
  Clock, 
  Send, 
  TrendingUp, 
  TrendingDown, 
  Minus,
  Activity,
  Shield,
  RefreshCw,
  ChevronRight
} from 'lucide-react'

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

interface Persona {
  id: string
  name: string
  type: string
  description: string
  default_prompts: string[]
  entitlements: string[]
  dashboard_widgets: string[]
}

interface ChatMessage {
  id: string
  persona_id: string
  role: string
  content: string
  timestamp: string
}

interface Incident {
  id: string
  title: string
  description: string
  severity: string
  status: string
  affected_systems: string[]
  ai_summary: string
  ai_recommendations: string[]
  created_at: string
  updated_at: string
}

interface EnvironmentChange {
  id: string
  title: string
  change_type: string
  description: string
  affected_systems: string[]
  ai_impact_analysis: string
  risk_level: string
  timestamp: string
}

interface ApprovalRequest {
  id: string
  title: string
  description: string
  action_type: string
  proposed_action: string
  risk_assessment: string
  ai_recommendation: string
  status: string
  requested_by: string
  created_at: string
}

interface DashboardMetric {
  id: string
  name: string
  value: string
  trend: string
  status: string
}

function App() {
  const [personas, setPersonas] = useState<Persona[]>([])
  const [selectedPersona, setSelectedPersona] = useState<Persona | null>(null)
  const [chatMessages, setChatMessages] = useState<ChatMessage[]>([])
  const [chatInput, setChatInput] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const [incidents, setIncidents] = useState<Incident[]>([])
  const [changes, setChanges] = useState<EnvironmentChange[]>([])
  const [approvals, setApprovals] = useState<ApprovalRequest[]>([])
  const [metrics, setMetrics] = useState<DashboardMetric[]>([])
  const [activeTab, setActiveTab] = useState('dashboard')
  const chatEndRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    fetchPersonas()
  }, [])

  useEffect(() => {
    if (selectedPersona) {
      fetchChatHistory()
      fetchIncidents()
      fetchChanges()
      fetchApprovals()
      fetchMetrics()
    }
  }, [selectedPersona])

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [chatMessages])

  const fetchPersonas = async () => {
    try {
      const response = await fetch(`${API_URL}/api/personas`)
      const data = await response.json()
      setPersonas(data)
      if (data.length > 0) {
        setSelectedPersona(data[0])
      }
    } catch (error) {
      console.error('Error fetching personas:', error)
    }
  }

  const fetchChatHistory = async () => {
    if (!selectedPersona) return
    try {
      const response = await fetch(`${API_URL}/api/chat/${selectedPersona.id}/history`)
      const data = await response.json()
      setChatMessages(data)
    } catch (error) {
      console.error('Error fetching chat history:', error)
    }
  }

  const fetchIncidents = async () => {
    if (!selectedPersona) return
    try {
      const response = await fetch(`${API_URL}/api/incidents?persona_id=${selectedPersona.id}`)
      const data = await response.json()
      setIncidents(data)
    } catch (error) {
      console.error('Error fetching incidents:', error)
    }
  }

  const fetchChanges = async () => {
    if (!selectedPersona) return
    try {
      const response = await fetch(`${API_URL}/api/changes?persona_id=${selectedPersona.id}`)
      const data = await response.json()
      setChanges(data)
    } catch (error) {
      console.error('Error fetching changes:', error)
    }
  }

  const fetchApprovals = async () => {
    if (!selectedPersona) return
    try {
      const response = await fetch(`${API_URL}/api/approvals?persona_id=${selectedPersona.id}`)
      const data = await response.json()
      setApprovals(data)
    } catch (error) {
      console.error('Error fetching approvals:', error)
    }
  }

  const fetchMetrics = async () => {
    if (!selectedPersona) return
    try {
      const response = await fetch(`${API_URL}/api/metrics?persona_id=${selectedPersona.id}`)
      const data = await response.json()
      setMetrics(data)
    } catch (error) {
      console.error('Error fetching metrics:', error)
    }
  }

  const sendMessage = async (message: string) => {
    if (!selectedPersona || !message.trim()) return
    
    setIsLoading(true)
    setChatInput('')
    
    const userMessage: ChatMessage = {
      id: Date.now().toString(),
      persona_id: selectedPersona.id,
      role: 'user',
      content: message,
      timestamp: new Date().toISOString()
    }
    setChatMessages(prev => [...prev, userMessage])
    
    try {
      const response = await fetch(`${API_URL}/api/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ persona_id: selectedPersona.id, message })
      })
      const data = await response.json()
      setChatMessages(prev => [...prev, data])
    } catch (error) {
      console.error('Error sending message:', error)
    } finally {
      setIsLoading(false)
    }
  }

  const handleApproval = async (approvalId: string, action: string) => {
    try {
      await fetch(`${API_URL}/api/approvals/${approvalId}/action`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ action })
      })
      fetchApprovals()
    } catch (error) {
      console.error('Error processing approval:', error)
    }
  }

  const getPersonaIcon = (type: string) => {
    switch (type) {
      case 'mainframe_sre': return <Server className="h-5 w-5" />
      case 'cloud_sre': return <Cloud className="h-5 w-5" />
      case 'network_sre': return <Network className="h-5 w-5" />
      default: return <Activity className="h-5 w-5" />
    }
  }

  const getSeverityColor = (severity: string) => {
    switch (severity) {
      case 'critical': return 'bg-red-500'
      case 'high': return 'bg-orange-500'
      case 'medium': return 'bg-yellow-500'
      case 'low': return 'bg-blue-500'
      default: return 'bg-gray-500'
    }
  }

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'open': return <AlertTriangle className="h-4 w-4 text-red-500" />
      case 'investigating': return <Clock className="h-4 w-4 text-yellow-500" />
      case 'resolved': return <CheckCircle className="h-4 w-4 text-green-500" />
      default: return <Activity className="h-4 w-4" />
    }
  }

  const getTrendIcon = (trend: string) => {
    switch (trend) {
      case 'up': return <TrendingUp className="h-4 w-4 text-green-500" />
      case 'down': return <TrendingDown className="h-4 w-4 text-red-500" />
      default: return <Minus className="h-4 w-4 text-gray-500" />
    }
  }

  const getMetricStatusColor = (status: string) => {
    switch (status) {
      case 'healthy': return 'text-green-500'
      case 'warning': return 'text-yellow-500'
      case 'critical': return 'text-red-500'
      default: return 'text-gray-500'
    }
  }

  const pendingApprovals = approvals.filter(a => a.status === 'pending')

  return (
    <div className="min-h-screen bg-zinc-950 text-zinc-50">
      <header className="border-b border-zinc-800 bg-zinc-900">
        <div className="container mx-auto px-4 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <Shield className="h-8 w-8 text-blue-500" />
              <div>
                <h1 className="text-xl font-bold">Agentic SRE Platform</h1>
                <p className="text-sm text-zinc-400">AI-Powered Site Reliability Engineering</p>
              </div>
            </div>
            <div className="flex items-center gap-2">
              {personas.map(persona => (
                <Button
                  key={persona.id}
                  variant={selectedPersona?.id === persona.id ? 'default' : 'outline'}
                  size="sm"
                  onClick={() => setSelectedPersona(persona)}
                  className="flex items-center gap-2"
                >
                  {getPersonaIcon(persona.type)}
                  {persona.name}
                </Button>
              ))}
            </div>
          </div>
        </div>
      </header>

      <main className="container mx-auto px-4 py-6">
        {selectedPersona && (
          <div className="mb-6">
            <Card className="bg-zinc-900 border-zinc-800">
              <CardHeader className="pb-2">
                <div className="flex items-center gap-3">
                  {getPersonaIcon(selectedPersona.type)}
                  <div>
                    <CardTitle>{selectedPersona.name}</CardTitle>
                    <CardDescription>{selectedPersona.description}</CardDescription>
                  </div>
                </div>
              </CardHeader>
            </Card>
          </div>
        )}

        <div className="grid grid-cols-12 gap-6">
          <div className="col-span-8">
            <Tabs value={activeTab} onValueChange={setActiveTab}>
              <TabsList className="bg-zinc-800 mb-4">
                <TabsTrigger value="dashboard">Dashboard</TabsTrigger>
                <TabsTrigger value="incidents">
                  Incidents
                  {incidents.filter(i => i.status !== 'resolved').length > 0 && (
                    <Badge variant="destructive" className="ml-2">
                      {incidents.filter(i => i.status !== 'resolved').length}
                    </Badge>
                  )}
                </TabsTrigger>
                <TabsTrigger value="changes">Changes</TabsTrigger>
                <TabsTrigger value="approvals">
                  Approvals
                  {pendingApprovals.length > 0 && (
                    <Badge variant="secondary" className="ml-2 bg-yellow-500 text-black">
                      {pendingApprovals.length}
                    </Badge>
                  )}
                </TabsTrigger>
              </TabsList>

              <TabsContent value="dashboard">
                <div className="grid grid-cols-2 gap-4">
                  {metrics.map(metric => (
                    <Card key={metric.id} className="bg-zinc-900 border-zinc-800">
                      <CardHeader className="pb-2">
                        <CardDescription>{metric.name}</CardDescription>
                      </CardHeader>
                      <CardContent>
                        <div className="flex items-center justify-between">
                          <span className={`text-2xl font-bold ${getMetricStatusColor(metric.status)}`}>
                            {metric.value}
                          </span>
                          {getTrendIcon(metric.trend)}
                        </div>
                      </CardContent>
                    </Card>
                  ))}
                </div>

                {incidents.filter(i => i.status !== 'resolved').length > 0 && (
                  <Card className="mt-4 bg-zinc-900 border-zinc-800">
                    <CardHeader>
                      <CardTitle className="flex items-center gap-2">
                        <AlertTriangle className="h-5 w-5 text-red-500" />
                        Active Incidents
                      </CardTitle>
                    </CardHeader>
                    <CardContent>
                      <div className="space-y-3">
                        {incidents.filter(i => i.status !== 'resolved').map(incident => (
                          <div 
                            key={incident.id} 
                            className="flex items-center justify-between p-3 bg-zinc-800 rounded-lg cursor-pointer hover:bg-zinc-700"
                            onClick={() => setActiveTab('incidents')}
                          >
                            <div className="flex items-center gap-3">
                              <div className={`w-2 h-2 rounded-full ${getSeverityColor(incident.severity)}`} />
                              <div>
                                <p className="font-medium">{incident.title}</p>
                                <p className="text-sm text-zinc-400">{incident.affected_systems.join(', ')}</p>
                              </div>
                            </div>
                            <div className="flex items-center gap-2">
                              {getStatusIcon(incident.status)}
                              <ChevronRight className="h-4 w-4 text-zinc-500" />
                            </div>
                          </div>
                        ))}
                      </div>
                    </CardContent>
                  </Card>
                )}

                {pendingApprovals.length > 0 && (
                  <Card className="mt-4 bg-zinc-900 border-zinc-800">
                    <CardHeader>
                      <CardTitle className="flex items-center gap-2">
                        <Clock className="h-5 w-5 text-yellow-500" />
                        Pending Approvals
                      </CardTitle>
                    </CardHeader>
                    <CardContent>
                      <div className="space-y-3">
                        {pendingApprovals.slice(0, 3).map(approval => (
                          <div 
                            key={approval.id} 
                            className="flex items-center justify-between p-3 bg-zinc-800 rounded-lg cursor-pointer hover:bg-zinc-700"
                            onClick={() => setActiveTab('approvals')}
                          >
                            <div>
                              <p className="font-medium">{approval.title}</p>
                              <p className="text-sm text-zinc-400">Requested by {approval.requested_by}</p>
                            </div>
                            <ChevronRight className="h-4 w-4 text-zinc-500" />
                          </div>
                        ))}
                      </div>
                    </CardContent>
                  </Card>
                )}
              </TabsContent>

              <TabsContent value="incidents">
                <div className="space-y-4">
                  {incidents.map(incident => (
                    <Card key={incident.id} className="bg-zinc-900 border-zinc-800">
                      <CardHeader>
                        <div className="flex items-center justify-between">
                          <div className="flex items-center gap-3">
                            <div className={`w-3 h-3 rounded-full ${getSeverityColor(incident.severity)}`} />
                            <CardTitle>{incident.title}</CardTitle>
                          </div>
                          <div className="flex items-center gap-2">
                            {getStatusIcon(incident.status)}
                            <Badge variant="outline" className="capitalize">{incident.status}</Badge>
                          </div>
                        </div>
                        <CardDescription>{incident.description}</CardDescription>
                      </CardHeader>
                      <CardContent>
                        <div className="space-y-4">
                          <div>
                            <p className="text-sm font-medium text-zinc-400 mb-1">Affected Systems</p>
                            <div className="flex gap-2">
                              {incident.affected_systems.map(system => (
                                <Badge key={system} variant="secondary">{system}</Badge>
                              ))}
                            </div>
                          </div>
                          <div className="bg-zinc-800 p-4 rounded-lg">
                            <p className="text-sm font-medium text-blue-400 mb-2">AI Analysis</p>
                            <p className="text-sm text-zinc-300">{incident.ai_summary}</p>
                          </div>
                          <div>
                            <p className="text-sm font-medium text-zinc-400 mb-2">AI Recommendations</p>
                            <ul className="space-y-1">
                              {incident.ai_recommendations.map((rec, idx) => (
                                <li key={idx} className="text-sm text-zinc-300 flex items-start gap-2">
                                  <span className="text-blue-400">{idx + 1}.</span>
                                  {rec}
                                </li>
                              ))}
                            </ul>
                          </div>
                        </div>
                      </CardContent>
                    </Card>
                  ))}
                </div>
              </TabsContent>

              <TabsContent value="changes">
                <div className="space-y-4">
                  {changes.map(change => (
                    <Card key={change.id} className="bg-zinc-900 border-zinc-800">
                      <CardHeader>
                        <div className="flex items-center justify-between">
                          <CardTitle>{change.title}</CardTitle>
                          <Badge variant="outline" className="capitalize">{change.change_type.replace('_', ' ')}</Badge>
                        </div>
                        <CardDescription>{change.description}</CardDescription>
                      </CardHeader>
                      <CardContent>
                        <div className="space-y-4">
                          <div>
                            <p className="text-sm font-medium text-zinc-400 mb-1">Affected Systems</p>
                            <div className="flex gap-2">
                              {change.affected_systems.map(system => (
                                <Badge key={system} variant="secondary">{system}</Badge>
                              ))}
                            </div>
                          </div>
                          <div className="flex items-center gap-2">
                            <p className="text-sm font-medium text-zinc-400">Risk Level:</p>
                            <Badge 
                              variant="outline" 
                              className={
                                change.risk_level === 'high' ? 'border-red-500 text-red-500' :
                                change.risk_level === 'medium' ? 'border-yellow-500 text-yellow-500' :
                                'border-green-500 text-green-500'
                              }
                            >
                              {change.risk_level.toUpperCase()}
                            </Badge>
                          </div>
                          <div className="bg-zinc-800 p-4 rounded-lg">
                            <p className="text-sm font-medium text-blue-400 mb-2">AI Impact Analysis</p>
                            <p className="text-sm text-zinc-300">{change.ai_impact_analysis}</p>
                          </div>
                        </div>
                      </CardContent>
                    </Card>
                  ))}
                </div>
              </TabsContent>

              <TabsContent value="approvals">
                <div className="space-y-4">
                  {approvals.map(approval => (
                    <Card key={approval.id} className="bg-zinc-900 border-zinc-800">
                      <CardHeader>
                        <div className="flex items-center justify-between">
                          <CardTitle>{approval.title}</CardTitle>
                          <Badge 
                            variant={
                              approval.status === 'pending' ? 'secondary' :
                              approval.status === 'approved' ? 'default' : 'destructive'
                            }
                            className={approval.status === 'pending' ? 'bg-yellow-500 text-black' : ''}
                          >
                            {approval.status.toUpperCase()}
                          </Badge>
                        </div>
                        <CardDescription>{approval.description}</CardDescription>
                      </CardHeader>
                      <CardContent>
                        <div className="space-y-4">
                          <div>
                            <p className="text-sm font-medium text-zinc-400 mb-1">Proposed Action</p>
                            <code className="block bg-zinc-800 p-3 rounded text-sm text-green-400 font-mono">
                              {approval.proposed_action}
                            </code>
                          </div>
                          <div>
                            <p className="text-sm font-medium text-zinc-400 mb-1">Risk Assessment</p>
                            <p className="text-sm text-zinc-300">{approval.risk_assessment}</p>
                          </div>
                          <div className="bg-zinc-800 p-4 rounded-lg">
                            <p className="text-sm font-medium text-blue-400 mb-2">AI Recommendation</p>
                            <p className="text-sm text-zinc-300">{approval.ai_recommendation}</p>
                          </div>
                          {approval.status === 'pending' && (
                            <div className="flex gap-3 pt-2">
                              <Button 
                                onClick={() => handleApproval(approval.id, 'approve')}
                                className="bg-green-600 hover:bg-green-700"
                              >
                                <CheckCircle className="h-4 w-4 mr-2" />
                                Approve
                              </Button>
                              <Button 
                                variant="destructive"
                                onClick={() => handleApproval(approval.id, 'reject')}
                              >
                                <XCircle className="h-4 w-4 mr-2" />
                                Reject
                              </Button>
                            </div>
                          )}
                        </div>
                      </CardContent>
                    </Card>
                  ))}
                </div>
              </TabsContent>
            </Tabs>
          </div>

          <div className="col-span-4">
            <Card className="bg-zinc-900 border-zinc-800 h-full flex flex-col">
              <CardHeader className="border-b border-zinc-800">
                <div className="flex items-center justify-between">
                  <CardTitle className="flex items-center gap-2">
                    <MessageSquare className="h-5 w-5" />
                    AI Assistant
                  </CardTitle>
                  <Button 
                    variant="ghost" 
                    size="sm"
                    onClick={fetchChatHistory}
                  >
                    <RefreshCw className="h-4 w-4" />
                  </Button>
                </div>
              </CardHeader>
              <CardContent className="flex-1 flex flex-col p-0">
                <ScrollArea className="flex-1 p-4" style={{ height: '400px' }}>
                  {chatMessages.length === 0 && selectedPersona && (
                    <div className="space-y-4">
                      <p className="text-sm text-zinc-400">
                        Start a conversation or try one of these prompts:
                      </p>
                      <div className="space-y-2">
                        {selectedPersona.default_prompts.map((prompt, idx) => (
                          <Button
                            key={idx}
                            variant="outline"
                            size="sm"
                            className="w-full justify-start text-left h-auto py-2 px-3"
                            onClick={() => sendMessage(prompt)}
                          >
                            {prompt}
                          </Button>
                        ))}
                      </div>
                    </div>
                  )}
                  <div className="space-y-4">
                    {chatMessages.map(msg => (
                      <div
                        key={msg.id}
                        className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}
                      >
                        <div
                          className={`max-w-[85%] rounded-lg p-3 ${
                            msg.role === 'user'
                              ? 'bg-blue-600 text-white'
                              : 'bg-zinc-800 text-zinc-100'
                          }`}
                        >
                          <p className="text-sm whitespace-pre-wrap">{msg.content}</p>
                        </div>
                      </div>
                    ))}
                    {isLoading && (
                      <div className="flex justify-start">
                        <div className="bg-zinc-800 rounded-lg p-3">
                          <div className="flex gap-1">
                            <div className="w-2 h-2 bg-zinc-500 rounded-full animate-bounce" />
                            <div className="w-2 h-2 bg-zinc-500 rounded-full animate-bounce" style={{ animationDelay: '0.1s' }} />
                            <div className="w-2 h-2 bg-zinc-500 rounded-full animate-bounce" style={{ animationDelay: '0.2s' }} />
                          </div>
                        </div>
                      </div>
                    )}
                    <div ref={chatEndRef} />
                  </div>
                </ScrollArea>
                <div className="p-4 border-t border-zinc-800">
                  <form
                    onSubmit={(e) => {
                      e.preventDefault()
                      sendMessage(chatInput)
                    }}
                    className="flex gap-2"
                  >
                    <Input
                      value={chatInput}
                      onChange={(e) => setChatInput(e.target.value)}
                      placeholder="Ask the AI assistant..."
                      className="bg-zinc-800 border-zinc-700"
                      disabled={isLoading}
                    />
                    <Button type="submit" disabled={isLoading || !chatInput.trim()}>
                      <Send className="h-4 w-4" />
                    </Button>
                  </form>
                </div>
              </CardContent>
            </Card>
          </div>
        </div>
      </main>
    </div>
  )
}

export default App
