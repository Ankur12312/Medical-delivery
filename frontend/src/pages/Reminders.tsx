import React, { useState, useEffect } from 'react';
import { Container, Paper, Typography, Box, Button, List, ListItem, ListItemText, ListItemSecondaryAction, IconButton, Dialog, DialogTitle, DialogContent, TextField, MenuItem, DialogActions } from '@mui/material';
import DeleteIcon from '@mui/icons-material/Delete';
import AddIcon from '@mui/icons-material/Add';

const Reminders: React.FC = () => {
  const [reminders, setReminders] = useState<any[]>([]);
  const [open, setOpen] = useState(false);
  const [formData, setFormData] = useState({
    medicine_name: '',
    reminder_type: 'dosage',
    reminder_time: '',
    frequency: 'daily',
    message: '',
  });

  useEffect(() => {
    fetchReminders();
  }, []);

  const fetchReminders = async () => {
    try {
      const token = localStorage.getItem('token');
      const response = await fetch('/api/reminders', {
        headers: {
          'Authorization': `Bearer ${token}`,
        },
      });

      if (response.ok) {
        const data = await response.json();
        setReminders(data.reminders);
      }
    } catch (err) {
      console.error('Error fetching reminders:', err);
    }
  };

  const handleCreateReminder = async () => {
    try {
      const token = localStorage.getItem('token');
      const response = await fetch('/api/reminders', {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(formData),
      });

      if (response.ok) {
        setOpen(false);
        fetchReminders();
        setFormData({
          medicine_name: '',
          reminder_type: 'dosage',
          reminder_time: '',
          frequency: 'daily',
          message: '',
        });
      }
    } catch (err) {
      console.error('Error creating reminder:', err);
    }
  };

  const handleDeleteReminder = async (id: number) => {
    try {
      const token = localStorage.getItem('token');
      await fetch(`/api/reminders/${id}`, {
        method: 'DELETE',
        headers: {
          'Authorization': `Bearer ${token}`,
        },
      });
      fetchReminders();
    } catch (err) {
      console.error('Error deleting reminder:', err);
    }
  };

  return (
    <Container maxWidth="md">
      <Paper sx={{ p: 4 }}>
        <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
          <Typography variant="h4">
            Medication Reminders
          </Typography>
          <Button variant="contained" startIcon={<AddIcon />} onClick={() => setOpen(true)}>
            Add Reminder
          </Button>
        </Box>

        {reminders.length === 0 ? (
          <Typography color="text.secondary">No reminders set</Typography>
        ) : (
          <List>
            {reminders.map((reminder) => (
              <ListItem key={reminder.id} divider>
                <ListItemText
                  primary={reminder.medicine_name}
                  secondary={`${reminder.reminder_type} - ${reminder.reminder_time} - ${reminder.frequency}`}
                />
                <ListItemSecondaryAction>
                  <IconButton edge="end" onClick={() => handleDeleteReminder(reminder.id)}>
                    <DeleteIcon />
                  </IconButton>
                </ListItemSecondaryAction>
              </ListItem>
            ))}
          </List>
        )}
      </Paper>

      <Dialog open={open} onClose={() => setOpen(false)} maxWidth="sm" fullWidth>
        <DialogTitle>Create Reminder</DialogTitle>
        <DialogContent>
          <TextField
            fullWidth
            label="Medicine Name"
            margin="normal"
            value={formData.medicine_name}
            onChange={(e) => setFormData({ ...formData, medicine_name: e.target.value })}
          />
          <TextField
            select
            fullWidth
            label="Reminder Type"
            margin="normal"
            value={formData.reminder_type}
            onChange={(e) => setFormData({ ...formData, reminder_type: e.target.value })}
          >
            <MenuItem value="dosage">Dosage</MenuItem>
            <MenuItem value="refill">Refill</MenuItem>
          </TextField>
          <TextField
            fullWidth
            label="Time (HH:MM)"
            margin="normal"
            value={formData.reminder_time}
            onChange={(e) => setFormData({ ...formData, reminder_time: e.target.value })}
            placeholder="14:30"
          />
          <TextField
            select
            fullWidth
            label="Frequency"
            margin="normal"
            value={formData.frequency}
            onChange={(e) => setFormData({ ...formData, frequency: e.target.value })}
          >
            <MenuItem value="daily">Daily</MenuItem>
            <MenuItem value="weekly">Weekly</MenuItem>
          </TextField>
          <TextField
            fullWidth
            label="Custom Message (Optional)"
            margin="normal"
            multiline
            rows={2}
            value={formData.message}
            onChange={(e) => setFormData({ ...formData, message: e.target.value })}
          />
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setOpen(false)}>Cancel</Button>
          <Button variant="contained" onClick={handleCreateReminder}>Create</Button>
        </DialogActions>
      </Dialog>
    </Container>
  );
};

export default Reminders;