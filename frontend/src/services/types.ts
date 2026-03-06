export interface EmailMessage {
  id: string;
  thread_id: string;
  sender: string;
  recipients: string[];
  subject: string;
  body: string;
  timestamp: string;
}

export interface EmailThread {
  id: string;
  thread_id: string;
  user_id: string;
  messages: EmailMessage[];
  priority?: 'urgent' | 'important' | 'informational';
  summary?: string;
  decisions: string[];
  questions: string[];
  is_meeting?: boolean;
  meeting_details?: {
    is_meeting: boolean;
    times: string[];
    participants: string[];
  };
  processed: boolean;
  created_at: string;
}

export interface Task {
  id: string;
  thread_id: string;
  user_id: string;
  description: string;
  owner?: string;
  deadline?: string;
  priority: 'high' | 'medium' | 'low';
  status: 'pending' | 'in_progress' | 'done';
  created_at: string;
}
