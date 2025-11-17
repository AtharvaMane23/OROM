import { useEffect, useState } from 'react';
import { Row, Col, Card, Statistic, Progress, Typography, Tag, Spin, Empty } from 'antd';
import {
  ProjectOutlined,
  UserOutlined,
  CheckCircleOutlined,
  ClockCircleOutlined,
  RiseOutlined,
  TrophyOutlined,
} from '@ant-design/icons';
import { LineChart, Line, BarChart, Bar, PieChart, Pie, Cell, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import { dashboardAPI, projectsAPI } from '../services/api';
import './Dashboard.css';

const { Title, Text } = Typography;

const COLORS = ['#667eea', '#764ba2', '#f093fb', '#4facfe', '#43e97b', '#fa709a'];

const Dashboard = () => {
  const [loading, setLoading] = useState(true);
  const [stats, setStats] = useState(null);
  const [projectProgress, setProjectProgress] = useState([]);

  useEffect(() => {
    fetchDashboardData();
  }, []);

  const fetchDashboardData = async () => {
    setLoading(true);
    try {
      const [statsRes, progressRes] = await Promise.all([
        dashboardAPI.getStats(),
        dashboardAPI.getProjectProgress(),
      ]);
      setStats(statsRes.data);
      setProjectProgress(progressRes.data);
    } catch (error) {
      console.error('Error fetching dashboard data:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div style={{ textAlign: 'center', padding: '100px 0' }}>
        <Spin size="large" />
      </div>
    );
  }

  if (!stats) {
    return <Empty description="No data available" />;
  }

  const projectStatusData = [
    { name: 'Active', value: stats.active_projects, color: '#667eea' },
    { name: 'Completed', value: stats.completed_projects, color: '#52c41a' },
    { name: 'Others', value: stats.total_projects - stats.active_projects - stats.completed_projects, color: '#999' },
  ];

  const taskStatusData = [
    { name: 'Completed', value: stats.completed_tasks },
    { name: 'In Progress', value: stats.in_progress_tasks },
    { name: 'Pending', value: stats.total_tasks - stats.completed_tasks - stats.in_progress_tasks },
  ];

  const topProjects = projectProgress.slice(0, 5);

  return (
    <div className="dashboard-container">
      <div className="dashboard-header">
        <Title level={2} style={{ margin: 0 }}>Dashboard</Title>
        <Text type="secondary">Real-time overview of your projects and team performance</Text>
      </div>

      {/* Stats Cards */}
      <Row gutter={[24, 24]} style={{ marginBottom: 24 }}>
        <Col xs={24} sm={12} lg={6}>
          <Card className="stat-card gradient-bg-primary" bordered={false}>
            <div className="stat-card-content">
              <div className="stat-icon">
                <ProjectOutlined />
              </div>
              <div>
                <Statistic
                  title={<span style={{ color: 'rgba(255,255,255,0.85)' }}>Total Projects</span>}
                  value={stats.total_projects}
                  valueStyle={{ color: '#fff', fontSize: 32, fontWeight: 700 }}
                />
                <Tag color="rgba(255,255,255,0.3)" style={{ marginTop: 8 }}>
                  {stats.active_projects} Active
                </Tag>
              </div>
            </div>
          </Card>
        </Col>

        <Col xs={24} sm={12} lg={6}>
          <Card className="stat-card gradient-bg-success" bordered={false}>
            <div className="stat-card-content">
              <div className="stat-icon">
                <UserOutlined />
              </div>
              <div>
                <Statistic
                  title={<span style={{ color: 'rgba(255,255,255,0.85)' }}>Total Employees</span>}
                  value={stats.total_employees}
                  valueStyle={{ color: '#fff', fontSize: 32, fontWeight: 700 }}
                />
                <Tag color="rgba(255,255,255,0.3)" style={{ marginTop: 8 }}>
                  Active Team
                </Tag>
              </div>
            </div>
          </Card>
        </Col>

        <Col xs={24} sm={12} lg={6}>
          <Card className="stat-card gradient-bg-info" bordered={false}>
            <div className="stat-card-content">
              <div className="stat-icon">
                <CheckCircleOutlined />
              </div>
              <div>
                <Statistic
                  title={<span style={{ color: 'rgba(255,255,255,0.85)' }}>Tasks Completed</span>}
                  value={stats.completed_tasks}
                  valueStyle={{ color: '#fff', fontSize: 32, fontWeight: 700 }}
                  suffix={`/ ${stats.total_tasks}`}
                />
                <Tag color="rgba(255,255,255,0.3)" style={{ marginTop: 8 }}>
                  {Math.round((stats.completed_tasks / stats.total_tasks) * 100)}% Done
                </Tag>
              </div>
            </div>
          </Card>
        </Col>

        <Col xs={24} sm={12} lg={6}>
          <Card className="stat-card gradient-bg-warning" bordered={false}>
            <div className="stat-card-content">
              <div className="stat-icon">
                <ClockCircleOutlined />
              </div>
              <div>
                <Statistic
                  title={<span style={{ color: 'rgba(255,255,255,0.85)' }}>Overdue Projects</span>}
                  value={stats.overdue_projects}
                  valueStyle={{ color: '#fff', fontSize: 32, fontWeight: 700 }}
                />
                <Tag color="rgba(255,255,255,0.3)" style={{ marginTop: 8 }}>
                  Needs Attention
                </Tag>
              </div>
            </div>
          </Card>
        </Col>
      </Row>

      <Row gutter={[24, 24]}>
        {/* Project Status Distribution */}
        <Col xs={24} lg={12}>
          <Card
            title={
              <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                <ProjectOutlined />
                <span>Project Status Distribution</span>
              </div>
            }
            className="chart-card"
          >
            <ResponsiveContainer width="100%" height={300}>
              <PieChart>
                <Pie
                  data={projectStatusData}
                  cx="50%"
                  cy="50%"
                  labelLine={false}
                  label={({ name, percent }) => `${name}: ${(percent * 100).toFixed(0)}%`}
                  outerRadius={100}
                  fill="#8884d8"
                  dataKey="value"
                >
                  {projectStatusData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={entry.color} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          </Card>
        </Col>

        {/* Task Status Overview */}
        <Col xs={24} lg={12}>
          <Card
            title={
              <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                <CheckCircleOutlined />
                <span>Task Status Overview</span>
              </div>
            }
            className="chart-card"
          >
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={taskStatusData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="name" />
                <YAxis />
                <Tooltip />
                <Bar dataKey="value" fill="#667eea" radius={[8, 8, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </Card>
        </Col>

        {/* Top Projects Progress */}
        <Col xs={24}>
          <Card
            title={
              <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                <TrophyOutlined />
                <span>Top Projects Progress</span>
              </div>
            }
            className="chart-card"
          >
            {topProjects.length > 0 ? (
              <div className="projects-progress-list">
                {topProjects.map((project, index) => (
                  <div key={project.id} className="project-progress-item">
                    <div className="project-progress-header">
                      <div>
                        <Text strong style={{ fontSize: 16 }}>
                          {project.project_code}
                        </Text>
                        <Text type="secondary" style={{ marginLeft: 8 }}>
                          {project.name}
                        </Text>
                      </div>
                      <div>
                        <Tag color={project.is_overdue ? 'error' : 'success'}>
                          {project.status}
                        </Tag>
                        <Text strong style={{ marginLeft: 8 }}>
                          {project.completion_percentage}%
                        </Text>
                      </div>
                    </div>
                    <Progress
                      percent={project.completion_percentage}
                      strokeColor={{
                        '0%': '#667eea',
                        '100%': '#764ba2',
                      }}
                      status={project.is_overdue ? 'exception' : 'normal'}
                      showInfo={false}
                    />
                    <div className="project-progress-stats">
                      <Text type="secondary">
                        BRD: {project.completed_brd_count}/{project.brd_count}
                      </Text>
                      <Text type="secondary">
                        Tasks: {project.completed_task_count}/{project.task_count}
                      </Text>
                      <Text type="secondary">
                        {new Date(project.end_date).toLocaleDateString()}
                      </Text>
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <Empty description="No projects available" />
            )}
          </Card>
        </Col>
      </Row>
    </div>
  );
};

export default Dashboard;
