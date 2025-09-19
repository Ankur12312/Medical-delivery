import React, { useState, useEffect } from 'react';
import { Container, Grid, Paper, Typography, Box, Card, CardContent, Button, LinearProgress, Chip } from '@mui/material';
import { useNavigate } from 'react-router-dom';
import UploadFileIcon from '@mui/icons-material/UploadFile';
import ShoppingCartIcon from '@mui/icons-material/ShoppingCart';
import NotificationsIcon from '@mui/icons-material/Notifications';
import LocalPharmacyIcon from '@mui/icons-material/LocalPharmacy';
import TimelineIcon from '@mui/icons-material/Timeline';

const PatientDashboard: React.FC = () => {
  const navigate = useNavigate();
  const [stats, setStats] = useState({
    totalPrescriptions: 0,
    activeOrders: 0,
    activeReminders: 0,
    recentOrders: []
  });

  useEffect(() => {
    fetchPatientStats();
  }, []);

  const fetchPatientStats = async () => {
    try {
      const token = localStorage.getItem('token');

      // Fetch prescriptions count
      const prescriptionsResponse = await fetch('/api/prescriptions', {
        headers: { 'Authorization': `Bearer ${token}` }
      });

      // Fetch orders
      const ordersResponse = await fetch('/api/orders', {
        headers: { 'Authorization': `Bearer ${token}` }
      });

      // Fetch reminders
      const remindersResponse = await fetch('/api/reminders', {
        headers: { 'Authorization': `Bearer ${token}` }
      });

      if (prescriptionsResponse.ok) {
        const prescriptionsData = await prescriptionsResponse.json();
        setStats(prev => ({ ...prev, totalPrescriptions: prescriptionsData.total || 0 }));
      }

      if (ordersResponse.ok) {
        const ordersData = await ordersResponse.json();
        const activeOrders = ordersData.orders?.filter((order: any) =>
          !['delivered', 'cancelled'].includes(order.status)
        ) || [];
        setStats(prev => ({
          ...prev,
          activeOrders: activeOrders.length,
          recentOrders: ordersData.orders?.slice(0, 3) || []
        }));
      }

      if (remindersResponse.ok) {
        const remindersData = await remindersResponse.json();
        setStats(prev => ({
          ...prev,
          activeReminders: remindersData.reminders?.filter((r: any) => r.is_active).length || 0
        }));
      }
    } catch (error) {
      console.error('Error fetching patient stats:', error);
    }
  };

  const quickActions = [
    {
      title: 'Upload Prescription',
      description: 'Upload your prescription and let AI extract medicine details',
      icon: <UploadFileIcon sx={{ fontSize: 40 }} />,
      action: () => navigate('/prescriptions'),
      color: '#4CAF50',
    },
    {
      title: 'Track Orders',
      description: 'View and track your medicine orders in real-time',
      icon: <ShoppingCartIcon sx={{ fontSize: 40 }} />,
      action: () => navigate('/orders'),
      color: '#2196F3',
    },
    {
      title: 'Set Reminders',
      description: 'Set medication reminders and never miss a dose',
      icon: <NotificationsIcon sx={{ fontSize: 40 }} />,
      action: () => navigate('/reminders'),
      color: '#FF9800',
    },
    {
      title: 'Find Pharmacies',
      description: 'Find nearby pharmacies for quick delivery',
      icon: <LocalPharmacyIcon sx={{ fontSize: 40 }} />,
      action: () => navigate('/pharmacies'),
      color: '#9C27B0',
    },
  ];

  const getStatusColor = (status: string) => {
    const colors: any = {
      pending: 'warning',
      confirmed: 'info',
      processing: 'info',
      out_for_delivery: 'primary',
      delivered: 'success',
      cancelled: 'error',
    };
    return colors[status] || 'default';
  };

  return (
    <Container maxWidth="lg">
      <Box sx={{ mb: 4 }}>
        <Typography variant="h4" gutterBottom>
          Patient Dashboard
        </Typography>
        <Typography variant="body1" color="text.secondary">
          Manage your prescriptions, orders, and medication reminders
        </Typography>
      </Box>

      {/* Stats Cards */}
      <Grid container spacing={3} sx={{ mb: 4 }}>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                Total Prescriptions
              </Typography>
              <Typography variant="h4" component="div">
                {stats.totalPrescriptions}
              </Typography>
              <Typography variant="body2">
                Uploaded prescriptions
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                Active Orders
              </Typography>
              <Typography variant="h4" component="div">
                {stats.activeOrders}
              </Typography>
              <Typography variant="body2">
                Orders in progress
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                Active Reminders
              </Typography>
              <Typography variant="h4" component="div">
                {stats.activeReminders}
              </Typography>
              <Typography variant="body2">
                Medication alerts set
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent sx={{ textAlign: 'center' }}>
              <TimelineIcon sx={{ fontSize: 40, color: '#4CAF50', mb: 1 }} />
              <Typography variant="h6">
                Health Score
              </Typography>
              <Box sx={{ mt: 1 }}>
                <LinearProgress variant="determinate" value={85} sx={{ height: 8, borderRadius: 4 }} />
                <Typography variant="body2" sx={{ mt: 1 }}>
                  85% Adherence
                </Typography>
              </Box>
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      {/* Quick Actions */}
      <Typography variant="h5" gutterBottom sx={{ mb: 2 }}>
        Quick Actions
      </Typography>
      <Grid container spacing={3} sx={{ mb: 4 }}>
        {quickActions.map((action, index) => (
          <Grid item xs={12} sm={6} md={3} key={index}>
            <Card sx={{
              height: '100%',
              cursor: 'pointer',
              transition: '0.3s',
              '&:hover': { transform: 'scale(1.02)', boxShadow: 3 }
            }}>
              <CardContent sx={{ textAlign: 'center' }}>
                <Box sx={{ color: action.color, mb: 2 }}>{action.icon}</Box>
                <Typography variant="h6" gutterBottom>
                  {action.title}
                </Typography>
                <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
                  {action.description}
                </Typography>
                <Button
                  variant="contained"
                  size="small"
                  onClick={action.action}
                  sx={{ backgroundColor: action.color }}
                >
                  Start
                </Button>
              </CardContent>
            </Card>
          </Grid>
        ))}
      </Grid>

      {/* Recent Activity */}
      <Grid container spacing={3}>
        <Grid item xs={12} md={8}>
          <Paper sx={{ p: 3 }}>
            <Typography variant="h6" gutterBottom>
              Recent Orders
            </Typography>
            {stats.recentOrders.length === 0 ? (
              <Typography variant="body2" color="text.secondary">
                No recent orders. Upload a prescription to get started!
              </Typography>
            ) : (
              stats.recentOrders.map((order: any) => (
                <Box key={order.id} sx={{
                  display: 'flex',
                  justifyContent: 'space-between',
                  alignItems: 'center',
                  py: 1,
                  borderBottom: '1px solid #eee'
                }}>
                  <Box>
                    <Typography variant="subtitle2">
                      Order #{order.order_number}
                    </Typography>
                    <Typography variant="body2" color="text.secondary">
                      {order.items_count} items • ₹{order.total_amount}
                    </Typography>
                  </Box>
                  <Chip
                    label={order.status}
                    color={getStatusColor(order.status) as any}
                    size="small"
                  />
                </Box>
              ))
            )}
            {stats.recentOrders.length > 0 && (
              <Button
                onClick={() => navigate('/orders')}
                sx={{ mt: 2 }}
              >
                View All Orders
              </Button>
            )}
          </Paper>
        </Grid>
        <Grid item xs={12} md={4}>
          <Paper sx={{ p: 3 }}>
            <Typography variant="h6" gutterBottom>
              Health Tips
            </Typography>
            <Box sx={{ mb: 2 }}>
              <Typography variant="subtitle2" gutterBottom>
                💊 Take medications on time
              </Typography>
              <Typography variant="body2" color="text.secondary">
                Set up reminders to maintain consistent medication schedules.
              </Typography>
            </Box>
            <Box sx={{ mb: 2 }}>
              <Typography variant="subtitle2" gutterBottom>
                📋 Keep prescriptions organized
              </Typography>
              <Typography variant="body2" color="text.secondary">
                Upload all your prescriptions for easy access and reordering.
              </Typography>
            </Box>
            <Box>
              <Typography variant="subtitle2" gutterBottom>
                🏥 Regular checkups
              </Typography>
              <Typography variant="body2" color="text.secondary">
                Schedule regular consultations with your healthcare provider.
              </Typography>
            </Box>
          </Paper>
        </Grid>
      </Grid>
    </Container>
  );
};

export default PatientDashboard;