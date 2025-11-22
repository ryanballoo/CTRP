import React, { useState, useRef, useContext } from "react";
import Papa from "papaparse";
import { AuthContext } from "../../../context/AuthContext";
import { 
  CloudArrowUpIcon,
  DocumentTextIcon,
  CheckCircleIcon,
  ExclamationTriangleIcon,
  XCircleIcon,
  ArrowDownTrayIcon,
  UsersIcon
} from '@heroicons/react/24/outline';

function CsvEmployeeUploadCard() {
  const { token } = useContext(AuthContext);
  const fileInputRef = useRef(null);
  
  const [isDragOver, setIsDragOver] = useState(false);
  const [uploadState, setUploadState] = useState('idle'); // idle, validating, uploading, success, error
  const [csvData, setCsvData] = useState(null);
  const [selectedFile, setSelectedFile] = useState(null);
  const [validationErrors, setValidationErrors] = useState([]);
  const [uploadProgress, setUploadProgress] = useState(0);
  const [uploadResults, setUploadResults] = useState(null);
  const [errorMessage, setErrorMessage] = useState('');

  // Required and optional CSV columns (matching backend expectations)
  const requiredColumns = ['firstName', 'lastName', 'email', 'department'];
  const optionalColumns = ['username', 'password'];
  const allValidColumns = [...requiredColumns, ...optionalColumns];

  // Handle file selection
  const handleFileSelect = (file) => {
    if (!file) return;

    if (file.type !== 'text/csv' && !file.name.endsWith('.csv')) {
      setErrorMessage('Please select a valid CSV file');
      setUploadState('error');
      return;
    }

    setUploadState('validating');
    setErrorMessage('');
    setValidationErrors([]);
    setSelectedFile(file); // Store the file for upload

    Papa.parse(file, {
      header: true,
      skipEmptyLines: true,
      complete: (results) => {
        validateCsvData(results.data, results.meta.fields);
      },
      error: (error) => {
        setErrorMessage(`CSV parsing error: ${error.message}`);
        setUploadState('error');
      }
    });
  };

  // Validate CSV data structure and content
  const validateCsvData = (data, fields) => {
    const errors = [];
    
    // Check for required columns
    const missingColumns = requiredColumns.filter(col => !fields.includes(col));
    if (missingColumns.length > 0) {
      errors.push(`Missing required columns: ${missingColumns.join(', ')}`);
    }

    // Check for unknown columns
    const unknownColumns = fields.filter(col => !allValidColumns.includes(col));
    if (unknownColumns.length > 0) {
      errors.push(`Unknown columns (will be ignored): ${unknownColumns.join(', ')}`);
    }

    // Validate data rows
    if (data.length === 0) {
      errors.push('CSV file is empty or contains no valid data rows');
    } else {
      data.forEach((row, index) => {
        const rowNumber = index + 2; // +2 because of header row and 0-based index
        
        // Check required fields
        requiredColumns.forEach(col => {
          if (!row[col] || row[col].trim() === '') {
            errors.push(`Row ${rowNumber}: Missing ${col}`);
          }
        });

        // Validate email format
        if (row.email && row.email.trim() !== '') {
          const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
          if (!emailRegex.test(row.email.trim())) {
            errors.push(`Row ${rowNumber}: Invalid email format`);
          }
        }

        // Validate phone format if provided
        if (row.phone && row.phone.trim() !== '') {
          const phoneRegex = /^[+]?[0-9\s\-()]{10,}$/;
          if (!phoneRegex.test(row.phone.trim())) {
            errors.push(`Row ${rowNumber}: Invalid phone format`);
          }
        }
      });
    }

    if (errors.length > 0) {
      setValidationErrors(errors);
      setUploadState('error');
    } else {
      setCsvData(data);
      setUploadState('idle');
    }
  };

  // Handle CSV upload to backend
  const handleUpload = async () => {
    if (!csvData || !token || !selectedFile) return;

    setUploadState('uploading');
    setUploadProgress(0);
    setErrorMessage('');

    try {
      const formData = new FormData();
      formData.append('file', selectedFile);

      const response = await fetch('/api/users/import-employees/', {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`,
        },
        body: formData
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.message || `HTTP ${response.status}: ${response.statusText}`);
      }

      const result = await response.json();
      
      // Transform backend response to match frontend expectations
      const transformedResults = {
        created_count: result.summary?.employees_created || 0,
        skipped_count: result.summary?.total_processed - result.summary?.employees_created || 0,
        credentials: result.created_employees?.map(emp => ({
          email: emp.email,
          username: emp.username,
          temporary_password: emp.generatedPassword || 'PROVIDED_IN_CSV',
          first_name: emp.firstName,
          last_name: emp.lastName,
          department: emp.department
        })) || []
      };
      
      setUploadResults(transformedResults);
      setUploadState('success');
      setUploadProgress(100);
      
      // Clear the file input and CSV data
      setCsvData(null);
      if (fileInputRef.current) {
        fileInputRef.current.value = '';
      }

    } catch (error) {
      setErrorMessage(error.message);
      setUploadState('error');
      setUploadProgress(0);
    }
  };

  // Handle credential download
  const handleDownloadCredentials = () => {
    if (!uploadResults?.credentials) return;

    const csvContent = [
      'email,username,temporary_password,first_name,last_name,department',
      ...uploadResults.credentials.map(cred => 
        `${cred.email},${cred.username},${cred.temporary_password},${cred.first_name},${cred.last_name},${cred.department}`
      )
    ].join('\n');

    const blob = new Blob([csvContent], { type: 'text/csv' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = `employee_credentials_${new Date().toISOString().split('T')[0]}.csv`;
    link.click();
    URL.revokeObjectURL(url);
  };

  // Reset component state
  const resetUpload = () => {
    setUploadState('idle');
    setCsvData(null);
    setSelectedFile(null);
    setValidationErrors([]);
    setUploadResults(null);
    setErrorMessage('');
    setUploadProgress(0);
    if (fileInputRef.current) {
      fileInputRef.current.value = '';
    }
  };

  // Drag and drop handlers
  const handleDragOver = (e) => {
    e.preventDefault();
    setIsDragOver(true);
  };

  const handleDragLeave = (e) => {
    e.preventDefault();
    setIsDragOver(false);
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setIsDragOver(false);
    const files = e.dataTransfer.files;
    if (files.length > 0) {
      handleFileSelect(files[0]);
    }
  };

  const handleFileInputChange = (e) => {
    const file = e.target.files?.[0];
    if (file) {
      handleFileSelect(file);
    }
  };

  return (
    <div className="bg-gradient-to-r from-slate-800 to-slate-900 rounded-lg p-6 border border-slate-600/20">
      {/* Upload Area */}
      {(uploadState === 'idle' || uploadState === 'validating') && !csvData && (
        <div
          className={`border-2 border-dashed rounded-lg p-8 text-center transition-colors ${
            isDragOver
              ? 'border-blue-400 bg-blue-400/10'
              : uploadState === 'validating'
              ? 'border-yellow-400 bg-yellow-400/10'
              : 'border-slate-600 hover:border-slate-500'
          }`}
          onDragOver={handleDragOver}
          onDragLeave={handleDragLeave}
          onDrop={handleDrop}
        >
          <div className="flex flex-col items-center space-y-4">
            {uploadState === 'validating' ? (
              <>
                <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-yellow-400"></div>
                <div className="text-yellow-400">
                  <h3 className="text-lg font-medium">Validating CSV...</h3>
                  <p className="text-sm">Please wait while we check your file</p>
                </div>
              </>
            ) : (
              <>
                <CloudArrowUpIcon className="h-12 w-12 text-gray-400" />
                <div className="text-gray-300">
                  <h3 className="text-lg font-medium mb-2">Upload Employee CSV</h3>
                  <p className="text-sm text-gray-400 mb-4">
                    Drag and drop your CSV file here, or click to browse
                  </p>
                  <button
                    onClick={() => fileInputRef.current?.click()}
                    className="inline-flex items-center px-4 py-2 border border-slate-600 rounded-md shadow-sm text-sm font-medium text-gray-300 bg-slate-800 hover:bg-slate-700 focus:outline-none focus:ring-2 focus:ring-blue-500"
                  >
                    <DocumentTextIcon className="h-4 w-4 mr-2" />
                    Select CSV File
                  </button>
                </div>
              </>
            )}
          </div>
          <input
            ref={fileInputRef}
            type="file"
            accept=".csv"
            onChange={handleFileInputChange}
            className="hidden"
          />
        </div>
      )}

      {/* CSV Data Preview */}
      {csvData && uploadState !== 'uploading' && uploadState !== 'success' && (
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-2 text-green-400">
              <CheckCircleIcon className="h-5 w-5" />
              <span className="font-medium">CSV Validated Successfully</span>
            </div>
            <button
              onClick={resetUpload}
              className="text-gray-400 hover:text-gray-300 text-sm"
            >
              Reset
            </button>
          </div>
          
          <div className="bg-slate-800 rounded p-4">
            <div className="flex items-center justify-between mb-3">
              <span className="text-gray-300 font-medium">
                Ready to import {csvData.length} employee{csvData.length !== 1 ? 's' : ''}
              </span>
              <button
                onClick={handleUpload}
                className="inline-flex items-center px-4 py-2 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-blue-600 hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500"
              >
                <UsersIcon className="h-4 w-4 mr-2" />
                Import Employees
              </button>
            </div>
            
            {/* Show first few rows as preview */}
            <div className="text-xs text-gray-400">
              Preview (first 3 rows):
              <div className="mt-2 space-y-1 font-mono">
                {csvData.slice(0, 3).map((row, index) => (
                  <div key={index} className="truncate">
                    {row.firstName} {row.lastName} ({row.email}) - {row.department}
                  </div>
                ))}
                {csvData.length > 3 && (
                  <div className="text-gray-500">... and {csvData.length - 3} more</div>
                )}
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Upload Progress */}
      {uploadState === 'uploading' && (
        <div className="space-y-4">
          <div className="flex items-center space-x-2 text-blue-400">
            <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-blue-400"></div>
            <span className="font-medium">Importing employees...</span>
          </div>
          <div className="w-full bg-gray-700 rounded-full h-2">
            <div 
              className="bg-blue-600 h-2 rounded-full transition-all duration-300"
              style={{ width: `${uploadProgress}%` }}
            ></div>
          </div>
        </div>
      )}

      {/* Upload Success */}
      {uploadState === 'success' && uploadResults && (
        <div className="space-y-4">
          <div className="flex items-center space-x-2 text-green-400">
            <CheckCircleIcon className="h-5 w-5" />
            <span className="font-medium">Import Completed Successfully!</span>
          </div>
          
          <div className="bg-green-900/20 border border-green-700 rounded-lg p-4">
            <div className="text-green-200 space-y-2">
              <div>✅ {uploadResults.created_count} employees created successfully</div>
              {uploadResults.skipped_count > 0 && (
                <div>⚠️ {uploadResults.skipped_count} employees skipped (already exist)</div>
              )}
              <div className="mt-4 flex items-center justify-between">
                <span className="text-sm">Download credentials for new employees:</span>
                <button
                  onClick={handleDownloadCredentials}
                  className="inline-flex items-center px-3 py-2 border border-green-600 rounded-md shadow-sm text-sm font-medium text-green-200 bg-green-800 hover:bg-green-700 focus:outline-none focus:ring-2 focus:ring-green-500"
                >
                  <ArrowDownTrayIcon className="h-4 w-4 mr-2" />
                  Download CSV
                </button>
              </div>
            </div>
          </div>
          
          <button
            onClick={resetUpload}
            className="w-full px-4 py-2 border border-slate-600 rounded-md shadow-sm text-sm font-medium text-gray-300 bg-slate-800 hover:bg-slate-700 focus:outline-none focus:ring-2 focus:ring-blue-500"
          >
            Import More Employees
          </button>
        </div>
      )}

      {/* Validation Errors */}
      {(uploadState === 'error' && validationErrors.length > 0) && (
        <div className="space-y-4">
          <div className="flex items-center space-x-2 text-red-400">
            <XCircleIcon className="h-5 w-5" />
            <span className="font-medium">CSV Validation Failed</span>
          </div>
          
          <div className="bg-red-900/20 border border-red-700 rounded-lg p-4">
            <div className="text-red-200 space-y-1">
              {validationErrors.map((error, index) => (
                <div key={index} className="flex items-start space-x-2">
                  <ExclamationTriangleIcon className="h-4 w-4 mt-0.5 flex-shrink-0" />
                  <span className="text-sm">{error}</span>
                </div>
              ))}
            </div>
          </div>
          
          <button
            onClick={resetUpload}
            className="w-full px-4 py-2 border border-slate-600 rounded-md shadow-sm text-sm font-medium text-gray-300 bg-slate-800 hover:bg-slate-700 focus:outline-none focus:ring-2 focus:ring-blue-500"
          >
            Try Again
          </button>
        </div>
      )}

      {/* Upload Error */}
      {(uploadState === 'error' && errorMessage && validationErrors.length === 0) && (
        <div className="space-y-4">
          <div className="flex items-center space-x-2 text-red-400">
            <XCircleIcon className="h-5 w-5" />
            <span className="font-medium">Upload Failed</span>
          </div>
          
          <div className="bg-red-900/20 border border-red-700 rounded-lg p-4">
            <div className="text-red-200 text-sm">{errorMessage}</div>
          </div>
          
          <button
            onClick={resetUpload}
            className="w-full px-4 py-2 border border-slate-600 rounded-md shadow-sm text-sm font-medium text-gray-300 bg-slate-800 hover:bg-slate-700 focus:outline-none focus:ring-2 focus:ring-blue-500"
          >
            Try Again
          </button>
        </div>
      )}
    </div>
  );
}

export default CsvEmployeeUploadCard;