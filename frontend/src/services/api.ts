import { UserInfo, DemoAccount, ChatMessage, SchoolAnalytics, SupportTicket } from '../types';

const API_BASE = '/api';

function getAuthHeader(): Record<string, string> {
  const token = localStorage.getItem('xyz_auth_token');
  return token ? { Authorization: `Bearer ${token}` } : {};
}

export async function login(customId: string): Promise<{ access_token: string; user: UserInfo }> {
  const res = await fetch(`${API_BASE}/auth/login`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ custom_id: customId }),
  });
  if (!res.ok) {
    const err = await res.json();
    throw new Error(err.detail || 'Login failed');
  }
  const data = await res.json();
  localStorage.setItem('xyz_auth_token', data.access_token);
  return data;
}

export async function fetchDemoAccounts(): Promise<DemoAccount[]> {
  const res = await fetch(`${API_BASE}/auth/demo-accounts`);
  if (!res.ok) return [];
  return res.json();
}

export async function fetchCurrentUser(): Promise<UserInfo> {
  const res = await fetch(`${API_BASE}/auth/me`, {
    headers: { ...getAuthHeader() },
  });
  if (!res.ok) throw new Error('Unauthenticated');
  return res.json();
}

export async function sendChatMessage(message: string, language: string = 'English'): Promise<any> {
  const res = await fetch(`${API_BASE}/chat/message`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', ...getAuthHeader() },
    body: JSON.stringify({ message, language }),
  });
  if (!res.ok) {
    const err = await res.json();
    throw new Error(err.detail || 'Chat request failed');
  }
  return res.json();
}

export async function clearChatHistory(): Promise<void> {
  await fetch(`${API_BASE}/chat/clear`, {
    method: 'POST',
    headers: { ...getAuthHeader() },
  });
}

export async function fetchStudentAttendance(studentId: string): Promise<any> {
  const res = await fetch(`${API_BASE}/students/${studentId}/attendance`, {
    headers: { ...getAuthHeader() },
  });
  if (!res.ok) {
    const err = await res.json();
    throw new Error(err.detail || 'Failed to fetch attendance');
  }
  return res.json();
}

export async function fetchChildAttendance(parentId: string): Promise<any> {
  const res = await fetch(`${API_BASE}/parents/${parentId}/child-attendance`, {
    headers: { ...getAuthHeader() },
  });
  if (!res.ok) {
    const err = await res.json();
    throw new Error(err.detail || 'Failed to fetch child attendance');
  }
  return res.json();
}

export async function fetchSchoolAnalytics(): Promise<SchoolAnalytics> {
  const res = await fetch(`${API_BASE}/analytics/attendance`, {
    headers: { ...getAuthHeader() },
  });
  if (!res.ok) {
    const err = await res.json();
    throw new Error(err.detail || 'Failed to fetch analytics');
  }
  return res.json();
}

export async function markAttendance(studentNameOrId: string, status: string, date: string = 'today'): Promise<any> {
  const res = await fetch(`${API_BASE}/attendance/mark`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', ...getAuthHeader() },
    body: JSON.stringify({ student_name_or_id: studentNameOrId, status, date }),
  });
  if (!res.ok) {
    const err = await res.json();
    throw new Error(err.detail || 'Failed to mark attendance');
  }
  return res.json();
}

export async function createSupportRequest(type: 'TEACHER_CALL' | 'MANAGEMENT_CALL', topic: string, details?: string): Promise<SupportTicket> {
  const endpoint = type === 'TEACHER_CALL' ? '/api/support/teacher' : '/api/support/management';
  const res = await fetch(endpoint, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', ...getAuthHeader() },
    body: JSON.stringify({ request_type: type, topic, details }),
  });
  if (!res.ok) {
    const err = await res.json();
    throw new Error(err.detail || 'Failed to submit support request');
  }
  return res.json();
}
