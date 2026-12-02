import { IsString, IsNumber, IsOptional, IsInt } from 'class-validator';

export class CreateUnscheduledMeetingDto {
  @IsNumber()
  class_id: number;

  @IsOptional()
  @IsInt()
  college_branch_id?: number | null;

  @IsString()
  course_code: string;

  @IsNumber()
  course_id: number;

  @IsNumber()
  class_size: number;

  @IsString()
  faculty_name: string;

  @IsNumber()
  program_id: number;

  @IsString()
  program_code: string;

  @IsString()
  type: string;

  @IsString()
  hours: string;

  @IsString()
  reason: string;

  @IsString()
  school_year: string;

  @IsString()
  semester: string;
}
