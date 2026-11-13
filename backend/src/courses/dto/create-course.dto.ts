import {
  IsInt,
  IsOptional,
  IsString,
  MaxLength,
  IsNumber,
  IsBoolean,
} from 'class-validator';
import { Type } from 'class-transformer';

export class CreateCourseDto {
  @IsOptional()
  @IsInt()
  curriculum_id?: number;

  @IsString()
  @MaxLength(100)
  course_code: string;

  @IsString()
  @MaxLength(255)
  course_title: string;

  @IsInt()
  course_semester: number;

  @IsInt()
  course_level: number;

  @IsInt()
  course_lec: number;

  @IsInt()
  course_lab: number;

  @IsOptional()
  @IsString()
  course_requisite?: string;

  @IsOptional()
  @Type(() => Number)
  @IsNumber()
  number_of_hours?: number;

  @IsInt()
  sequence_number: number;

  @IsBoolean()
  @IsOptional()
  is_field?: boolean; // optional, default false
}
