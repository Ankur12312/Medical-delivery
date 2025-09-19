import React, { useState } from 'react';
import { Container, Paper, Typography, Box, Button, Alert, CircularProgress } from '@mui/material';
import CloudUploadIcon from '@mui/icons-material/CloudUpload';
import { useNavigate } from 'react-router-dom';

const PrescriptionUpload: React.FC = () => {
  const navigate = useNavigate();
  const [file, setFile] = useState<File | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [result, setResult] = useState<any>(null);

  const handleFileChange = (event: React.ChangeEvent<HTMLInputElement>) => {
    if (event.target.files && event.target.files[0]) {
      setFile(event.target.files[0]);
      setError('');
    }
  };

  const handleUpload = async () => {
    if (!file) {
      setError('Please select a file');
      return;
    }

    setLoading(true);
    const formData = new FormData();
    formData.append('file', file);

    try {
      const token = localStorage.getItem('token');
      const response = await fetch('/api/prescriptions/upload', {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`,
        },
        body: formData,
      });

      const data = await response.json();

      if (response.ok) {
        setResult(data);
      } else {
        setError(data.error || 'Upload failed');
      }
    } catch (err) {
      setError('Network error. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <Container maxWidth="md">
      <Paper sx={{ p: 4 }}>
        <Typography variant="h4" gutterBottom>
          Upload Prescription
        </Typography>

        {error && <Alert severity="error" sx={{ mb: 2 }}>{error}</Alert>}

        {!result ? (
          <Box>
            <Box
              sx={{
                border: '2px dashed #ccc',
                borderRadius: 2,
                p: 4,
                textAlign: 'center',
                mb: 3,
              }}
            >
              <CloudUploadIcon sx={{ fontSize: 60, color: '#ccc', mb: 2 }} />
              <Typography variant="body1" color="text.secondary" gutterBottom>
                {file ? file.name : 'Click to select prescription image'}
              </Typography>
              <input
                type="file"
                accept="image/*,.pdf"
                onChange={handleFileChange}
                style={{ display: 'none' }}
                id="file-input"
              />
              <label htmlFor="file-input">
                <Button variant="outlined" component="span">
                  Select File
                </Button>
              </label>
            </Box>

            <Button
              variant="contained"
              fullWidth
              onClick={handleUpload}
              disabled={!file || loading}
              startIcon={loading ? <CircularProgress size={20} /> : <CloudUploadIcon />}
            >
              {loading ? 'Processing...' : 'Upload & Extract'}
            </Button>
          </Box>
        ) : (
          <Box>
            <Alert severity="success" sx={{ mb: 2 }}>
              Prescription processed successfully!
            </Alert>

            <Typography variant="h6" gutterBottom>
              Extracted Medicines:
            </Typography>

            {result.ocr_result?.medicines?.map((med: any, index: number) => (
              <Paper key={index} sx={{ p: 2, mb: 2, bgcolor: '#f5f5f5' }}>
                <Typography variant="subtitle1">
                  <strong>{med.name}</strong>
                </Typography>
                {med.dosage && <Typography variant="body2">Dosage: {med.dosage}</Typography>}
                {med.frequency && <Typography variant="body2">Frequency: {med.frequency}</Typography>}
                {med.duration && <Typography variant="body2">Duration: {med.duration}</Typography>}
              </Paper>
            ))}

            <Box sx={{ mt: 3, display: 'flex', gap: 2 }}>
              <Button variant="contained" onClick={() => navigate('/orders')}>
                Place Order
              </Button>
              <Button variant="outlined" onClick={() => setResult(null)}>
                Upload Another
              </Button>
            </Box>
          </Box>
        )}
      </Paper>
    </Container>
  );
};

export default PrescriptionUpload;