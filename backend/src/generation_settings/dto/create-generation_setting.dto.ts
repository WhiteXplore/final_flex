import {
  IsString,
  IsInt,
  IsNumber,
  IsArray,
  IsBoolean,
  IsOptional,
  Min,
  Max,
  IsIn,
} from 'class-validator';

export class CreateGenerationSettingDto {
  @IsString()
  school_year: string;

  @IsInt()
  @Min(1)
  @Max(3)
  semester: number;

  // Scheduling Time
  @IsInt()
  @Min(0)
  @Max(23)
  start_hour: number;

  @IsInt()
  @Min(1)
  @Max(23)
  end_hour: number;

  @IsArray()
  @IsString({ each: true })
  allowed_days: string[];

  // Distribution
  @IsNumber()
  @Min(0)
  @Max(1)
  target_face_to_face_percentage: number;

  @IsNumber()
  @Min(0)
  @Max(1)
  online_percentage: number;

  // Branch IDs
  @IsInt()
  @Min(0)
  main_branch_id: number;

  @IsInt()
  @Min(0)
  samal_branch_id: number;

  @IsInt()
  @Min(0)
  dapecol_branch_id: number;

  @IsInt()
  @Min(0)
  iaas_institute_id: number;

  @IsOptional()
  @IsBoolean()
  is_active?: boolean;
}
