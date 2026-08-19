export type UserRole = 'student' | 'parent' | 'teacher' | 'principal';

export interface UserInfo {
  user_id: string;
  username: string;
  full_name: string;
  role: UserRole;
  custom_id: string;
  student_id?: string;
  parent_id?: string;
  teacher_id?: string;
}

export interface DemoAccount {
  custom_id: string;
  full_name: string;
  role: UserRole;
  username: string;
}

export interface PipelineLogTrace {
  step: string;
  details: string;
  status: 'SUCCESS' | 'WARNING' | 'DENIED' | 'BLOCKED';
}

export interface ChatMessage {
  id: string;
  sender: 'user' | 'ai';
  text: string;
  timestamp: string;
  intent?: string;
  persona?: string;
  tool_executed?: string;
  tool_result?: any;
  authorization?: {
    is_allowed: boolean;
    reason: string;
  };
  escalation_offered?: boolean;
  escalation_type?: string;
  pipeline_trace?: PipelineLogTrace[];
}

export interface AttendanceRecord {
  date: string;
  status: 'present' | 'absent' | 'late';
  marked_by?: string;
}

export interface AttendanceSummary {
  student_id: string;
  student_name: string;
  class_name: string;
  overall_percentage: number;
  recent_records: AttendanceRecord[];
}

export interface SchoolAnalytics {
  total_students: number;
  overall_attendance_percentage: number;
  class_wise: Record<string, number>;
  recent_trend: { date: string; rate: number }[];
}

export interface SupportTicket {
  request_id: string;
  request_type: string;
  status: string;
  created_by: string;
  topic: string;
  created_at: string;
}
