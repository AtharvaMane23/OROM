import { useEffect, useState } from 'react';
import {
  Table,
  Card,
  Button,
  Space,
  Tag,
  Input,
  Select,
  Modal,
  Form,
  DatePicker,
  InputNumber,
  message,
  Progress,
  Typography,
} from 'antd';
import {
  PlusOutlined,
  SearchOutlined,
  EditOutlined,
  DeleteOutlined,
  EyeOutlined,
} from '@ant-design/icons';
import { useNavigate } from 'react-router-dom';
import { projectsAPI, usersAPI } from '../services/api';
import dayjs from 'dayjs';

const { Title } = Typography;
const { TextArea } = Input;
const { Option } = Select;

const Projects = () => {
  const [loading, setLoading] = useState(false);
  const [projects, setProjects] = useState([]);
  const [managers, setManagers] = useState([]);
  const [modalVisible, setModalVisible] = useState(false);
  const [editingProject, setEditingProject] = useState(null);
  const [searchText, setSearchText] = useState('');
  const [statusFilter, setStatusFilter] = useState(null);
  const [form] = Form.useForm();
  const navigate = useNavigate();

  useEffect(() => {
    fetchProjects();
    fetchManagers();
  }, []);

  const fetchProjects = async () => {
    setLoading(true);
    try {
      const response = await projectsAPI.getAll();
      setProjects(response.data.results || response.data);
    } catch (error) {
      message.error('Failed to fetch projects');
    } finally {
      setLoading(false);
    }
  };

  const fetchManagers = async () => {
    try {
      const response = await usersAPI.getAll({ role: 'MANAGER,ADMIN' });
      setManagers(response.data.results || response.data);
    } catch (error) {
      console.error('Failed to fetch managers:', error);
    }
  };

  const handleCreateEdit = () => {
    form.validateFields().then(async (values) => {
      const payload = {
        ...values,
        start_date: values.start_date.format('YYYY-MM-DD'),
        end_date: values.end_date.format('YYYY-MM-DD'),
      };

      try {
        if (editingProject) {
          await projectsAPI.update(editingProject.id, payload);
          message.success('Project updated successfully');
        } else {
          await projectsAPI.create(payload);
          message.success('Project created successfully');
        }
        setModalVisible(false);
        form.resetFields();
        setEditingProject(null);
        fetchProjects();
      } catch (error) {
        message.error(error.response?.data?.detail || 'Operation failed');
      }
    });
  };

  const handleEdit = (record) => {
    setEditingProject(record);
    form.setFieldsValue({
      ...record,
      start_date: dayjs(record.start_date),
      end_date: dayjs(record.end_date),
    });
    setModalVisible(true);
  };

  const handleDelete = (id) => {
    Modal.confirm({
      title: 'Are you sure you want to delete this project?',
      content: 'This action cannot be undone.',
      okText: 'Yes, Delete',
      okType: 'danger',
      onOk: async () => {
        try {
          await projectsAPI.delete(id);
          message.success('Project deleted successfully');
          fetchProjects();
        } catch (error) {
          message.error('Failed to delete project');
        }
      },
    });
  };

  const statusColors = {
    PLANNING: 'blue',
    IN_PROGRESS: 'processing',
    ON_HOLD: 'warning',
    COMPLETED: 'success',
    CANCELLED: 'error',
  };

  const priorityColors = {
    LOW: 'default',
    MEDIUM: 'blue',
    HIGH: 'orange',
    CRITICAL: 'red',
  };

  const columns = [
    {
      title: 'Project Code',
      dataIndex: 'project_code',
      key: 'project_code',
      fixed: 'left',
      width: 120,
      render: (text) => <strong>{text}</strong>,
    },
    {
      title: 'Project Name',
      dataIndex: 'name',
      key: 'name',
      width: 250,
      ellipsis: true,
    },
    {
      title: 'Status',
      dataIndex: 'status',
      key: 'status',
      width: 120,
      filters: [
        { text: 'Planning', value: 'PLANNING' },
        { text: 'In Progress', value: 'IN_PROGRESS' },
        { text: 'On Hold', value: 'ON_HOLD' },
        { text: 'Completed', value: 'COMPLETED' },
        { text: 'Cancelled', value: 'CANCELLED' },
      ],
      onFilter: (value, record) => record.status === value,
      render: (status) => <Tag color={statusColors[status]}>{status.replace('_', ' ')}</Tag>,
    },
    {
      title: 'Priority',
      dataIndex: 'priority',
      key: 'priority',
      width: 100,
      render: (priority) => <Tag color={priorityColors[priority]}>{priority}</Tag>,
    },
    {
      title: 'Progress',
      dataIndex: 'completion_percentage',
      key: 'completion_percentage',
      width: 150,
      render: (percent) => (
        <Progress
          percent={percent}
          size="small"
          strokeColor={{ '0%': '#667eea', '100%': '#764ba2' }}
        />
      ),
    },
    {
      title: 'Manager',
      dataIndex: ['manager_details', 'full_name'],
      key: 'manager',
      width: 150,
    },
    {
      title: 'Start Date',
      dataIndex: 'start_date',
      key: 'start_date',
      width: 120,
      render: (date) => dayjs(date).format('MMM D, YYYY'),
    },
    {
      title: 'End Date',
      dataIndex: 'end_date',
      key: 'end_date',
      width: 120,
      render: (date) => dayjs(date).format('MMM D, YYYY'),
    },
    {
      title: 'Actions',
      key: 'actions',
      fixed: 'right',
      width: 150,
      render: (_, record) => (
        <Space size="small">
          <Button
            type="text"
            icon={<EyeOutlined />}
            onClick={() => navigate(`/projects/${record.id}`)}
          />
          <Button
            type="text"
            icon={<EditOutlined />}
            onClick={() => handleEdit(record)}
          />
          <Button
            type="text"
            danger
            icon={<DeleteOutlined />}
            onClick={() => handleDelete(record.id)}
          />
        </Space>
      ),
    },
  ];

  const filteredProjects = projects.filter((project) => {
    const matchesSearch =
      project.name.toLowerCase().includes(searchText.toLowerCase()) ||
      project.project_code.toLowerCase().includes(searchText.toLowerCase());
    const matchesStatus = !statusFilter || project.status === statusFilter;
    return matchesSearch && matchesStatus;
  });

  return (
    <div>
      <Card
        title={<Title level={3}>Projects</Title>}
        extra={
          <Button
            type="primary"
            icon={<PlusOutlined />}
            onClick={() => {
              setEditingProject(null);
              form.resetFields();
              setModalVisible(true);
            }}
            style={{
              background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
              border: 'none',
            }}
          >
            Create Project
          </Button>
        }
      >
        <Space style={{ marginBottom: 16, width: '100%' }} direction="vertical">
          <Space>
            <Input
              placeholder="Search projects..."
              prefix={<SearchOutlined />}
              value={searchText}
              onChange={(e) => setSearchText(e.target.value)}
              style={{ width: 300 }}
            />
            <Select
              placeholder="Filter by status"
              allowClear
              style={{ width: 200 }}
              onChange={setStatusFilter}
            >
              <Option value="PLANNING">Planning</Option>
              <Option value="IN_PROGRESS">In Progress</Option>
              <Option value="ON_HOLD">On Hold</Option>
              <Option value="COMPLETED">Completed</Option>
              <Option value="CANCELLED">Cancelled</Option>
            </Select>
          </Space>
        </Space>

        <Table
          columns={columns}
          dataSource={filteredProjects}
          rowKey="id"
          loading={loading}
          scroll={{ x: 1500 }}
          pagination={{ pageSize: 10 }}
        />
      </Card>

      <Modal
        title={editingProject ? 'Edit Project' : 'Create Project'}
        open={modalVisible}
        onOk={handleCreateEdit}
        onCancel={() => {
          setModalVisible(false);
          setEditingProject(null);
          form.resetFields();
        }}
        width={800}
        okText={editingProject ? 'Update' : 'Create'}
      >
        <Form form={form} layout="vertical">
          <Form.Item
            name="name"
            label="Project Name"
            rules={[{ required: true, message: 'Please enter project name' }]}
          >
            <Input placeholder="Enter project name" />
          </Form.Item>

          <Form.Item
            name="project_code"
            label="Project Code"
            rules={[{ required: true, message: 'Please enter project code' }]}
          >
            <Input placeholder="e.g., PROJ-001" />
          </Form.Item>

          <Form.Item
            name="description"
            label="Description"
            rules={[{ required: true, message: 'Please enter description' }]}
          >
            <TextArea rows={4} placeholder="Enter project description" />
          </Form.Item>

          <Space style={{ width: '100%' }} size="large">
            <Form.Item
              name="status"
              label="Status"
              rules={[{ required: true }]}
              style={{ flex: 1 }}
            >
              <Select placeholder="Select status">
                <Option value="PLANNING">Planning</Option>
                <Option value="IN_PROGRESS">In Progress</Option>
                <Option value="ON_HOLD">On Hold</Option>
                <Option value="COMPLETED">Completed</Option>
                <Option value="CANCELLED">Cancelled</Option>
              </Select>
            </Form.Item>

            <Form.Item
              name="priority"
              label="Priority"
              rules={[{ required: true }]}
              style={{ flex: 1 }}
            >
              <Select placeholder="Select priority">
                <Option value="LOW">Low</Option>
                <Option value="MEDIUM">Medium</Option>
                <Option value="HIGH">High</Option>
                <Option value="CRITICAL">Critical</Option>
              </Select>
            </Form.Item>
          </Space>

          <Form.Item
            name="manager"
            label="Project Manager"
            rules={[{ required: true, message: 'Please select a manager' }]}
          >
            <Select placeholder="Select manager">
              {managers.map((manager) => (
                <Option key={manager.id} value={manager.id}>
                  {manager.full_name} ({manager.role})
                </Option>
              ))}
            </Select>
          </Form.Item>

          <Space style={{ width: '100%' }} size="large">
            <Form.Item
              name="start_date"
              label="Start Date"
              rules={[{ required: true }]}
              style={{ flex: 1 }}
            >
              <DatePicker style={{ width: '100%' }} />
            </Form.Item>

            <Form.Item
              name="end_date"
              label="End Date"
              rules={[{ required: true }]}
              style={{ flex: 1 }}
            >
              <DatePicker style={{ width: '100%' }} />
            </Form.Item>
          </Space>

          <Form.Item name="budget" label="Budget">
            <InputNumber
              style={{ width: '100%' }}
              prefix="$"
              placeholder="Enter budget"
              min={0}
              step={1000}
            />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  );
};

export default Projects;
