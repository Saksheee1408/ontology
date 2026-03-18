import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { HttpClient } from '@angular/common/http';

interface PipelineResponse {
  schema_url: string;
  data_url: string;
  schema_preview: any;
  data_preview: any;
  entities_count: number;
  relations_count: number;
}

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './app.component.html',
  styleUrl: './app.component.css'
})
export class AppComponent {
  title = 'Ontology Generator';
  inputText = '';
  isLoading = false;
  result: PipelineResponse | null = null;
  error: string | null = null;

  constructor(private http: HttpClient) { }

  generate() {
    if (!this.inputText.trim()) return;

    this.isLoading = true;
    this.error = null;
    this.result = null;

    this.http.post<PipelineResponse>('http://localhost:8000/generate', { text: this.inputText })
      .subscribe({
        next: (res) => {
          this.result = res;
          this.isLoading = false;
        },
        error: (err) => {
          console.error(err);
          this.error = err.error?.detail || err.message || 'An error occurred';
          this.isLoading = false;
        }
      });
  }

  // Helper to pretty print JSON
  prettyParams(json: any): string {
    return JSON.stringify(json, null, 2);
  }
}
