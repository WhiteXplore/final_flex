import {
  IsOptional,
  IsString,
  IsInt,
  IsNumber,
  MaxLength,
} from 'class-validator';
import { Type } from 'class-transformer';

export class CreateFinalGeneratedSpecialScheduledDto {
  @IsOptional()
  @Type(() => Number)
  @IsInt()
  class_id?: number;

  @IsOptional()
  @IsString()
  @MaxLength(50)
  set_name?: string;

  @IsOptional()
  @Type(() => Number)
  @IsInt()
  course_level?: number;

  @IsOptional()
  @IsString()
  @MaxLength(50)
  course_code?: string;

  @IsOptional()
  @Type(() => Number)
  @IsInt()
  course_id?: number;

  @IsOptional()
  @Type(() => Number)
  @IsInt()
  program_id?: number;

  @IsOptional()
  @IsString()
  @MaxLength(50)
  program_name?: string;

  @IsOptional()
  @IsString()
  @MaxLength(50)
  program_code?: string;

  @IsOptional()
  @IsString()
  @MaxLength(50)
  program_category?: string;

  @IsOptional()
  @Type(() => Number)
  @IsInt()
  institute_id?: number;

  @IsOptional()
  @IsString()
  @MaxLength(50)
  type?: string;

  @IsOptional()
  @IsString()
  @MaxLength(50)
  day?: string;

  @IsOptional()
  @Type(() => Number)
  @IsInt()
  week_number?: number;

  @IsOptional()
  @Type(() => Number)
  @IsInt()
  meeting_index?: number;

  @IsOptional()
  @Type(() => Number)
  @IsInt()
  meetings_total?: number;

  @IsOptional()
  @Type(() => Number)
  @IsNumber()
  start_hour?: number;

  @IsOptional()
  @Type(() => Number)
  @IsNumber()
  duration?: number;

  @IsOptional()
  @IsString()
  @MaxLength(50)
  time_slot?: string;

  @IsOptional()
  @Type(() => Number)
  @IsNumber()
  counted_hours?: number;

  @IsOptional()
  @Type(() => Number)
  @IsNumber()
  course_total_hours?: number;

  @IsOptional()
  @Type(() => Number)
  @IsInt()
  room_id?: number;

  @IsOptional()
  @IsString()
  @MaxLength(100)
  room_name?: string;

  @IsOptional()
  @IsString()
  @MaxLength(50)
  room_type?: string;

  @IsOptional()
  @Type(() => Number)
  @IsInt()
  room_capacity?: number;

  @IsOptional()
  @Type(() => Number)
  @IsInt()
  class_size?: number;

  @IsOptional()
  @IsString()
  @MaxLength(50)
  schedule_type?: string;

  @IsOptional()
  @Type(() => Number)
  @IsInt()
  faculty_id?: number;

  @IsOptional()
  @IsString()
  @MaxLength(255)
  faculty_name?: string;

  @IsOptional()
  @IsString()
  @MaxLength(255)
  employment_type?: string;

  @IsOptional()
  @Type(() => Number)
  @IsInt()
  college_branch_id?: number;

  @IsOptional()
  @IsString()
  school_year?: string; // e.g., "2025 - 2026"

  @IsOptional()
  @IsString()
  semester?: string; // e.g., "1st"
}
