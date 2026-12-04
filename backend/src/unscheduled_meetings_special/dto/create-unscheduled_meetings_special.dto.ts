import {
  IsString,
  IsOptional,
  IsInt,
  IsNotEmpty,
  IsNumber,
} from 'class-validator';
import { Type } from 'class-transformer';

export class CreateUnscheduledMeetingsSpecialDto {
  @Type(() => Number)
  @IsInt()
  class_id: number;

  @IsOptional()
  @Type(() => Number)
  @IsInt()
  college_branch_id?: number | null;

  @IsString()
  @IsNotEmpty()
  course_code: string;

  @Type(() => Number)
  @IsInt()
  course_id: number;

  @Type(() => Number)
  @IsInt()
  class_size: number;

  @IsString()
  @IsNotEmpty()
  faculty_name: string;

  @Type(() => Number)
  @IsInt()
  program_id: number;

  @IsString()
  @IsNotEmpty()
  program_code: string;

  @IsString()
  @IsNotEmpty()
  type: string;

  @IsString()
  hours: string;

  @IsString()
  reason: string;

  @IsString()
  @IsNotEmpty()
  school_year: string;

  @IsString()
  @IsNotEmpty()
  semester: string;
}
